from rest_framework import serializers
from .models import HanziLibrary, CustomContent


class HanziLibrarySerializer(serializers.ModelSerializer):
    class Meta:
        model = HanziLibrary
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'created_by']


class HanziListSerializer(serializers.ModelSerializer):
    """列表用精简序列化器"""

    class Meta:
        model = HanziLibrary
        fields = ['id', 'character', 'pinyin', 'level', 'strokes', 'image_url']


class CustomContentSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomContent
        fields = '__all__'
        read_only_fields = ['id', 'created_at', 'parent']
