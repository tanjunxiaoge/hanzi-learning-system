from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from datetime import date

from .models import RewardBadge, ChildReward, PointRecord
from .serializers import (
    RewardBadgeSerializer, ChildRewardSerializer, PointRecordSerializer
)
from accounts.models import User


class RewardsViewSet(viewsets.GenericViewSet):

    def _get_child(self, child_id, parent):
        return User.objects.get(id=child_id, parent=parent, role=User.Role.CHILD)

    @action(methods=['get'], detail=False,
            url_path='child/(?P<child_id>[^/.]+)/profile')
    def reward_profile(self, request, child_id=None):
        """获取孩子奖励档案"""
        try:
            child = self._get_child(child_id, request.user)
        except User.DoesNotExist:
            return Response({'error': '孩子不存在'}, status=404)

        profile, _ = ChildReward.objects.get_or_create(child=child)
        return Response(ChildRewardSerializer(profile).data)

    @action(methods=['post'], detail=False,
            url_path='child/(?P<child_id>[^/.]+)/checkin')
    def checkin(self, request, child_id=None):
        """每日签到"""
        try:
            child = self._get_child(child_id, request.user)
        except User.DoesNotExist:
            return Response({'error': '孩子不存在'}, status=404)

        profile, _ = ChildReward.objects.get_or_create(child=child)
        today = date.today()

        if profile.last_checkin_date == today:
            return Response({'message': '今天已签到', 'points': profile.current_points})

        # 检查连续签到
        if profile.last_checkin_date:
            delta = (today - profile.last_checkin_date).days
            if delta == 1:
                profile.consecutive_days += 1
            else:
                profile.consecutive_days = 1
        else:
            profile.consecutive_days = 1

        # 连续签到奖励递增
        bonus = min(profile.consecutive_days, 7) * 2
        profile.total_points += bonus
        profile.current_points += bonus
        profile.last_checkin_date = today
        profile.save()

        PointRecord.objects.create(
            child=child, points=bonus,
            reason=f'连续签到第{profile.consecutive_days}天'
        )

        return Response({
            'message': f'签到成功! 获得{bonus}积分',
            'points': profile.current_points,
            'consecutive_days': profile.consecutive_days,
        })

    @action(methods=['get'], detail=False,
            url_path='child/(?P<child_id>[^/.]+)/history')
    def point_history(self, request, child_id=None):
        """积分记录"""
        try:
            child = self._get_child(child_id, request.user)
        except User.DoesNotExist:
            return Response({'error': '孩子不存在'}, status=404)

        records = PointRecord.objects.filter(child=child).order_by('-created_at')[:50]
        return Response(PointRecordSerializer(records, many=True).data)

    @action(methods=['get'], detail=False, url_path='badges')
    def badges(self, request):
        """所有徽章列表"""
        badges = RewardBadge.objects.all()
        return Response(RewardBadgeSerializer(badges, many=True).data)
