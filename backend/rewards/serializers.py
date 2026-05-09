from rest_framework import serializers
from .models import RewardBadge, ChildReward, PointRecord


class RewardBadgeSerializer(serializers.ModelSerializer):
    class Meta:
        model = RewardBadge
        fields = '__all__'


class ChildRewardSerializer(serializers.ModelSerializer):
    child_name = serializers.CharField(source='child.username', read_only=True)
    badges = RewardBadgeSerializer(many=True, read_only=True)

    class Meta:
        model = ChildReward
        fields = ['id', 'child', 'child_name', 'total_points',
                  'current_points', 'badges', 'consecutive_days',
                  'last_checkin_date']


class PointRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = PointRecord
        fields = ['id', 'child', 'points', 'reason', 'created_at']
        read_only_fields = ['id', 'created_at']
