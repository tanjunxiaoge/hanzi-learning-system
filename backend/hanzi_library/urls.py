from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import HanziLibraryViewSet, CustomContentViewSet

router = DefaultRouter()
router.register(r'library', HanziLibraryViewSet, basename='hanzi-library')
router.register(r'custom', CustomContentViewSet, basename='custom-content')

urlpatterns = router.urls
