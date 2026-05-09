from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import TestingViewSet

router = DefaultRouter()
router.register(r'', TestingViewSet, basename='testing')

urlpatterns = router.urls
