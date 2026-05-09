from django.urls import path
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import RegisterView, ChildViewSet, ParentViewSet

router = DefaultRouter()
router.register(r'register', RegisterView, basename='register')
router.register(r'children', ChildViewSet, basename='children')
router.register(r'parent', ParentViewSet, basename='parent')

urlpatterns = [
    path('login/', TokenObtainPairView.as_view(), name='token_obtain'),
    path('refresh/', TokenRefreshView.as_view(), name='token_refresh'),
] + router.urls
