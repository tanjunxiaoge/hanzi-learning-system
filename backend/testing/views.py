import random
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone

from .models import TestRecord, TestDetail
from .serializers import (
    TestRecordSerializer, TestRecordDetailSerializer,
    TestGenerateSerializer, TestSubmitSerializer, TestQuestionSerializer
)
from learning.models import LearningRecord
from learning.sm2 import update_mastery_score
from accounts.models import User
from hanzi_library.models import HanziLibrary


class TestingViewSet(viewsets.GenericViewSet):
    serializer_class = TestRecordSerializer

    def _get_child(self, child_id, parent):
        return User.objects.get(id=child_id, parent=parent, role=User.Role.CHILD)

    @action(methods=['post'], detail=False,
            url_path='child/(?P<child_id>[^/.]+)/generate')
    def generate_test(self, request, child_id=None):
        """POST /api/testing/child/{childId}/generate - 生成测试题"""
        try:
            child = self._get_child(child_id, request.user)
        except User.DoesNotExist:
            return Response({'error': '孩子不存在'}, status=404)

        serializer = TestGenerateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        question_count = serializer.validated_data['question_count']

        # 70% 来自"学习中"，30% 来自"待复习"
        learning_records = list(LearningRecord.objects.filter(
            child=child, status='learning'
        ).select_related('hanzi'))
        review_records = list(LearningRecord.objects.filter(
            child=child, status='review'
        ).select_related('hanzi'))

        learning_count = int(question_count * 0.7)
        review_count = question_count - learning_count

        selected_learning = random.sample(
            learning_records, min(learning_count, len(learning_records))
        ) if learning_records else []
        selected_review = random.sample(
            review_records, min(review_count, len(review_records))
        ) if review_records else []

        selected_records = selected_learning + selected_review
        random.shuffle(selected_records)

        # 根据年龄选择题型
        is_young = child.age and child.age <= 5

        questions = []
        for record in selected_records:
            hanzi = record.hanzi
            if is_young:
                q_type = random.choice(['listen', 'picture'])
            else:
                q_type = random.choice(['listen', 'picture', 'spell', 'fill_blank'])

            question = self._build_question(hanzi, q_type)
            questions.append(question)

        # 创建测试记录
        test_record = TestRecord.objects.create(
            child=child,
            test_type='listen',  # 混合类型，默认标记
            total_questions=len(questions),
        )

        return Response({
            'test_id': test_record.id,
            'questions': questions,
            'total_questions': len(questions),
        })

    def _build_question(self, hanzi, q_type):
        """根据题型构建题目"""
        question = {
            'hanzi_id': hanzi.id,
            'character': hanzi.character,
            'question_type': q_type,
        }

        if q_type == 'listen':
            question['prompt'] = '请听读音，选择正确的汉字'
            question['audio_url'] = hanzi.audio_url
            # 生成干扰选项
            distractors = list(HanziLibrary.objects.exclude(
                id=hanzi.id
            ).order_by('?')[:3].values_list('character', flat=True))
            options = distractors + [hanzi.character]
            random.shuffle(options)
            question['options'] = options
            question['correct_answer'] = hanzi.character

        elif q_type == 'picture':
            question['prompt'] = '请看图片，选择对应的汉字'
            question['image_url'] = hanzi.image_url
            distractors = list(HanziLibrary.objects.exclude(
                id=hanzi.id
            ).order_by('?')[:3].values_list('character', flat=True))
            options = distractors + [hanzi.character]
            random.shuffle(options)
            question['options'] = options
            question['correct_answer'] = hanzi.character

        elif q_type == 'spell':
            question['prompt'] = f'请将部件组合成汉字: {hanzi.character}'
            question['correct_answer'] = hanzi.character

        elif q_type == 'fill_blank':
            sentence = hanzi.example_sentence or f'请写出"{hanzi.character}"字'
            question['prompt'] = f'填空: {sentence.replace(hanzi.character, "___")}'
            question['correct_answer'] = hanzi.character

        return question

    @action(methods=['post'], detail=False,
            url_path='child/(?P<child_id>[^/.]+)/submit')
    def submit_test(self, request, child_id=None):
        """POST /api/testing/child/{childId}/submit - 提交测试"""
        try:
            child = self._get_child(child_id, request.user)
        except User.DoesNotExist:
            return Response({'error': '孩子不存在'}, status=404)

        serializer = TestSubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        test_id = request.data.get('test_id')
        answers = serializer.validated_data['answers']

        try:
            test_record = TestRecord.objects.get(id=test_id, child=child)
        except TestRecord.DoesNotExist:
            return Response({'error': '测试记录不存在'}, status=404)

        correct_count = 0
        details = []

        for answer in answers:
            hanzi_id = answer.get('hanzi_id')
            user_answer = answer.get('answer', '')
            question_type = answer.get('question_type', '')

            try:
                hanzi = HanziLibrary.objects.get(id=hanzi_id)
            except HanziLibrary.DoesNotExist:
                continue

            correct_answer = hanzi.character
            is_correct = (user_answer.strip() == correct_answer)

            if is_correct:
                correct_count += 1

            # 记录答题详情
            detail = TestDetail.objects.create(
                test=test_record,
                hanzi=hanzi,
                question_type=question_type,
                correct_answer=correct_answer,
                user_answer=user_answer,
                is_correct=is_correct,
            )
            details.append(detail)

            # 更新学习台账
            try:
                record = LearningRecord.objects.get(child=child, hanzi=hanzi)
            except LearningRecord.DoesNotExist:
                record = LearningRecord.objects.create(child=child, hanzi=hanzi)

            quality = 5 if is_correct else 2
            update_mastery_score(record, is_correct, quality)
            record.save()

        # 更新测试记录
        total = len(answers)
        test_record.correct_count = correct_count
        test_record.total_questions = total
        test_record.total_score = int(correct_count / total * 100) if total > 0 else 0
        test_record.finished_at = timezone.now()
        test_record.save()

        return Response({
            'test_id': test_record.id,
            'total_questions': total,
            'correct_count': correct_count,
            'total_score': test_record.total_score,
            'accuracy': test_record.accuracy,
            'incorrect_chars': [
                {
                    'hanzi_id': d.hanzi_id,
                    'character': d.hanzi.character,
                    'user_answer': d.user_answer,
                    'correct_answer': d.correct_answer,
                }
                for d in details if not d.is_correct
            ],
        })

    @action(methods=['get'], detail=False,
            url_path='child/(?P<child_id>[^/.]+)/history')
    def history(self, request, child_id=None):
        """获取测试历史"""
        try:
            child = self._get_child(child_id, request.user)
        except User.DoesNotExist:
            return Response({'error': '孩子不存在'}, status=404)

        records = TestRecord.objects.filter(child=child).order_by('-started_at')
        page = self.paginate_queryset(records)
        if page is not None:
            return self.get_paginated_response(TestRecordSerializer(page, many=True).data)
        return Response(TestRecordSerializer(records, many=True).data)

    @action(methods=['get'], detail=False,
            url_path='records/(?P<record_id>[^/.]+)')
    def detail(self, request, record_id=None):
        """获取单次测试详情"""
        try:
            record = TestRecord.objects.get(id=record_id)
        except TestRecord.DoesNotExist:
            return Response({'error': '测试记录不存在'}, status=404)

        if record.child.parent != request.user:
            return Response({'error': '无权访问'}, status=403)

        return Response(TestRecordDetailSerializer(record).data)
