from rest_framework import viewsets, permissions, filters
from .models import HanziLibrary, CustomContent
from .serializers import HanziLibrarySerializer, HanziListSerializer, CustomContentSerializer


class HanziLibraryViewSet(viewsets.ReadOnlyModelViewSet):
    """汉字库 (只读, 管理员可编辑)"""
    queryset = HanziLibrary.objects.all()
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['character', 'pinyin']
    ordering_fields = ['level', 'strokes']

    def get_serializer_class(self):
        if self.action == 'list':
            return HanziListSerializer
        return HanziLibrarySerializer

    def get_queryset(self):
        qs = super().get_queryset()
        level = self.request.query_params.get('level')
        if level:
            qs = qs.filter(level=level)
        return qs


class CustomContentViewSet(viewsets.ModelViewSet):
    """自定义内容 (家长操作)"""
    serializer_class = CustomContentSerializer

    def get_queryset(self):
        return CustomContent.objects.filter(parent=self.request.user)

    def perform_create(self, serializer):
        serializer.save(parent=self.request.user)
