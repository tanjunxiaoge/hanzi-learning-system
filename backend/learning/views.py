from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, Avg, Q
from django.utils import timezone

from .models import LearningRecord
from .serializers import (
    LearningRecordSerializer, LearningFeedbackSerializer,
    LedgerStatsSerializer
)
from .sm2 import update_mastery_score, get_due_reviews, get_new_chars_for_child
from accounts.models import User
from hanzi_library.serializers import HanziListSerializer


class LearningViewSet(viewsets.GenericViewSet):
    serializer_class = LearningRecordSerializer

    def _get_child(self, child_id, parent):
        """验证并返回孩子对象"""
        return User.objects.get(id=child_id, parent=parent, role=User.Role.CHILD)

    @action(methods=['get'], detail=False, url_path='child/(?P<child_id>[^/.]+)/today-study')
    def today_study(self, request, child_id=None):
        """GET /api/learning/child/{childId}/today-study - 今日推荐"""
        try:
            child = self._get_child(child_id, request.user)
        except User.DoesNotExist:
            return Response({'error': '孩子不存在'}, status=404)

        # 获取到期待复习的字
        review_records = get_due_reviews(child.id, limit=3)
        review_data = LearningRecordSerializer(review_records, many=True).data

        # 获取推荐新字
        new_limit = child.daily_word_limit or 5
        new_chars = get_new_chars_for_child(child, limit=new_limit)
        new_data = HanziListSerializer(new_chars, many=True).data

        return Response({
            'child_id': child_id,
            'child_name': child.username,
            'new_chars': new_data,
            'review_chars': review_data,
            'date': timezone.now().date().isoformat(),
        })

    @action(methods=['post'], detail=False,
            url_path='child/(?P<child_id>[^/.]+)/records/(?P<record_id>[^/.]+)/feedback')
    def feedback(self, request, child_id=None, record_id=None):
        """POST /api/learning/child/{childId}/records/{recordId}/feedback"""
        try:
            child = self._get_child(child_id, request.user)
        except User.DoesNotExist:
            return Response({'error': '孩子不存在'}, status=404)

        try:
            record = LearningRecord.objects.get(id=record_id, child=child)
        except LearningRecord.DoesNotExist:
            return Response({'error': '学习记录不存在'}, status=404)

        serializer = LearningFeedbackSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        is_known = serializer.validated_data['is_known']
        quality = serializer.validated_data['quality']

        if is_known and quality < 3:
            quality = 3  # 表示认识，最低质量3

        update_mastery_score(record, is_known, quality)
        record.save()

        return Response(LearningRecordSerializer(record).data)

    @action(methods=['get'], detail=False, url_path='child/(?P<child_id>[^/.]+)/ledger')
    def ledger(self, request, child_id=None):
        """GET /api/learning/child/{childId}/ledger - 生字台账"""
        try:
            child = self._get_child(child_id, request.user)
        except User.DoesNotExist:
            return Response({'error': '孩子不存在'}, status=404)

        queryset = LearningRecord.objects.filter(child=child).select_related('hanzi')

        # 按状态过滤
        status_filter = request.query_params.get('status')
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        # 按掌握度排序
        ordering = request.query_params.get('ordering', '-updated_at')
        queryset = queryset.order_by(ordering)

        # 搜索
        search = request.query_params.get('search')
        if search:
            queryset = queryset.filter(hanzi__character__icontains=search)

        # 分页
        page = self.paginate_queryset(queryset)
        if page is not None:
            return self.get_paginated_response(LearningRecordSerializer(page, many=True).data)

        return Response(LearningRecordSerializer(queryset, many=True).data)

    @action(methods=['get'], detail=False, url_path='child/(?P<child_id>[^/.]+)/stats')
    def stats(self, request, child_id=None):
        """学习统计"""
        try:
            child = self._get_child(child_id, request.user)
        except User.DoesNotExist:
            return Response({'error': '孩子不存在'}, status=404)

        records = LearningRecord.objects.filter(child=child)
        today = timezone.now().date()

        stats = {
            'total_learning': records.filter(status='learning').count(),
            'total_review': records.filter(status='review').count(),
            'total_mastered': records.filter(status='mastered').count(),
            'total_count': records.count(),
            'average_mastery': records.aggregate(avg=Avg('mastery_score'))['avg'] or 0,
            'today_studied': records.filter(last_tested_at__date=today).count(),
            'weak_words': records.filter(
                Q(wrong_count__gte=3) | Q(mastery_score__lt=60)
            ).count(),
        }
        return Response(stats)

    @action(methods=['post'], detail=False,
            url_path='child/(?P<child_id>[^/.]+)/batch-status')
    def batch_update_status(self, request, child_id=None):
        """批量更新台账状态"""
        try:
            child = self._get_child(child_id, request.user)
        except User.DoesNotExist:
            return Response({'error': '孩子不存在'}, status=404)

        record_ids = request.data.get('record_ids', [])
        new_status = request.data.get('status')

        if new_status not in ['learning', 'review', 'mastered']:
            return Response({'error': '无效的状态'}, status=400)

        updated = LearningRecord.objects.filter(
            id__in=record_ids, child=child
        ).update(status=new_status)

        return Response({'updated_count': updated})
