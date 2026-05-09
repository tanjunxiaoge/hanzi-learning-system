from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenObtainPairView
from .models import User
from .serializers import (
    UserSerializer, ChildProfileSerializer, ChildSettingsSerializer,
    RegisterSerializer
)


class RegisterView(viewsets.GenericViewSet):
    """用户注册"""
    permission_classes = [permissions.AllowAny]
    serializer_class = RegisterSerializer

    @action(methods=['post'], detail=False)
    def register(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class ChildViewSet(viewsets.ModelViewSet):
    """孩子管理 (家长操作)"""
    serializer_class = ChildProfileSerializer

    def get_queryset(self):
        parent = self.request.user
        return User.objects.filter(parent=parent, role=User.Role.CHILD)

    def perform_create(self, serializer):
        serializer.save(role=User.Role.CHILD, parent=self.request.user)

    @action(methods=['put'], detail=True, url_path='settings')
    def update_settings(self, request, pk=None):
        """家长更新孩子学习设置"""
        child = self.get_object()
        serializer = ChildSettingsSerializer(child, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @action(methods=['get'], detail=True, url_path='profile')
    def profile(self, request, pk=None):
        """获取孩子完整档案"""
        child = self.get_object()
        return Response(ChildProfileSerializer(child).data)


class ParentViewSet(viewsets.GenericViewSet):
    """家长自己的账户管理"""
    serializer_class = UserSerializer

    @action(methods=['get', 'put'], detail=False, url_path='me')
    def me(self, request):
        if request.method == 'GET':
            return Response(UserSerializer(request.user).data)
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    @action(methods=['get'], detail=False, url_path='children')
    def my_children(self, request):
        children = User.objects.filter(parent=request.user, role=User.Role.CHILD)
        return Response(ChildProfileSerializer(children, many=True).data)
