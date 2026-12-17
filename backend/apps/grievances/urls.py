from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import GrievanceViewSet

router = DefaultRouter()
router.register("records", GrievanceViewSet, basename="grievance")

urlpatterns = [
    path("", include(router.urls)),
]
