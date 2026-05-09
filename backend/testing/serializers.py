from rest_framework import serializers
from .models import TestRecord, TestDetail


class TestDetailSerializer(serializers.ModelSerializer):
    character = serializers.CharField(source='hanzi.character', read_only=True)

    class Meta:
        model = TestDetail
        fields = ['id', 'hanzi', 'character', 'question_type',
                  'correct_answer', 'user_answer', 'is_correct']


class TestRecordSerializer(serializers.ModelSerializer):
    child_name = serializers.CharField(source='child.username', read_only=True)

    class Meta:
        model = TestRecord
        fields = ['id', 'child', 'child_name', 'test_type', 'total_questions',
                  'correct_count', 'total_score', 'started_at', 'finished_at']
        read_only_fields = ['id', 'started_at', 'finished_at']


class TestRecordDetailSerializer(serializers.ModelSerializer):
    details = TestDetailSerializer(many=True, read_only=True)
    child_name = serializers.CharField(source='child.username', read_only=True)

    class Meta:
        model = TestRecord
        fields = ['id', 'child', 'child_name', 'test_type', 'total_questions',
                  'correct_count', 'total_score', 'details',
                  'started_at', 'finished_at']


class TestGenerateSerializer(serializers.Serializer):
    """生成测试题请求"""
    question_count = serializers.IntegerField(default=10, min_value=5, max_value=30)


class TestSubmitSerializer(serializers.Serializer):
    """提交测试答案请求"""
    answers = serializers.ListField(
        child=serializers.DictField(),
        min_length=1
    )


class TestQuestionSerializer(serializers.Serializer):
    """单道测试题"""
    question_id = serializers.IntegerField()
    hanzi_id = serializers.IntegerField()
    character = serializers.CharField()
    question_type = serializers.CharField()
    prompt = serializers.CharField()
    options = serializers.ListField(child=serializers.CharField(), required=False)
    audio_url = serializers.URLField(required=False)
    image_url = serializers.URLField(required=False)
