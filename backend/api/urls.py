from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DatasetUploadViewSet

router = DefaultRouter()
router.register(r'upload', DatasetUploadViewSet, basename='upload')

urlpatterns = [
    path('', include(router.urls)),
]
