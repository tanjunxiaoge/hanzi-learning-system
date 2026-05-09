from rest_framework import serializers
from .models import LearningRecord


class LearningRecordSerializer(serializers.ModelSerializer):
    character = serializers.CharField(source='hanzi.character', read_only=True)
    pinyin = serializers.CharField(source='hanzi.pinyin', read_only=True)
    image_url = serializers.URLField(source='hanzi.image_url', read_only=True)
    audio_url = serializers.URLField(source='hanzi.audio_url', read_only=True)
    example_words = serializers.JSONField(source='hanzi.example_words', read_only=True)

    class Meta:
        model = LearningRecord
        fields = [
            'id', 'child', 'hanzi', 'character', 'pinyin', 'image_url',
            'audio_url', 'example_words', 'mastery_score', 'status',
            'study_count', 'wrong_count', 'consecutive_correct',
            'last_tested_at', 'next_review_at', 'last_review_interval',
            'ease_factor', 'created_at'
        ]
        read_only_fields = ['id', 'child', 'study_count', 'wrong_count',
                            'consecutive_correct', 'last_tested_at',
                            'next_review_at', 'last_review_interval',
                            'ease_factor', 'created_at']


class LearningFeedbackSerializer(serializers.Serializer):
    """学习反馈请求"""
    is_known = serializers.BooleanField(required=True)
    quality = serializers.IntegerField(default=3, min_value=0, max_value=5)


class TodayStudySerializer(serializers.Serializer):
    """今日推荐响应"""
    new_chars = HanziListSerializer(many=True, read_only=True)
    review_chars = LearningRecordSerializer(many=True, read_only=True)


class LedgerStatsSerializer(serializers.Serializer):
    """台账统计"""
    total_learning = serializers.IntegerField()
    total_review = serializers.IntegerField()
    total_mastered = serializers.IntegerField()
    average_mastery = serializers.FloatField()
    today_studied = serializers.IntegerField()
