from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import JobListingViewSet, ApplicationViewSet, ProfileViewSet

router = DefaultRouter()
router.register(r'jobs', JobListingViewSet)
router.register(r'applications', ApplicationViewSet)
router.register(r'profiles', ProfileViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
