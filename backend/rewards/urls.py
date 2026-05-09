from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import RewardsViewSet

router = DefaultRouter()
router.register(r'', RewardsViewSet, basename='rewards')

urlpatterns = router.urls
