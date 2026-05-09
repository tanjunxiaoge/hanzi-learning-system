from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'role', 'age', 'grade', 'avatar',
                  'daily_word_limit', 'daily_test_limit', 'date_joined']
        read_only_fields = ['id', 'date_joined']


class ChildProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'age', 'grade', 'avatar',
                  'daily_word_limit', 'daily_test_limit']
        read_only_fields = ['id']

    def validate_age(self, value):
        if value and (value < 2 or value > 18):
            raise serializers.ValidationError('年龄应在2-18岁之间')
        return value


class ChildSettingsSerializer(serializers.ModelSerializer):
    """家长更新孩子学习设置"""

    class Meta:
        model = User
        fields = ['daily_word_limit', 'daily_test_limit', 'grade']


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ['username', 'password', 'role', 'age', 'grade']

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user
