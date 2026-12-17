from django.db import connection
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.authorization.permissions import HasRoleOrPermission

from .models import District, Mandal, State, SystemConfiguration, Village
from .serializers import (
    DistrictSerializer,
    MandalSerializer,
    StateSerializer,
    SystemConfigurationSerializer,
    VillageSerializer,
)


class HealthCheckView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response(
            {
                "status": "healthy",
                "service": "RationTrack PDS Backend",
                "timestamp": timezone.now().isoformat(),
            }
        )


class ReadinessCheckView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
            db_status = "connected"
        except Exception:
            return Response(
                {"status": "unready", "database": "disconnected"},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return Response({"status": "ready", "database": db_status})


class StateViewSet(viewsets.ModelViewSet):
    queryset = State.objects.all()
    serializer_class = StateSerializer
    filterset_fields = ["is_active"]
    search_fields = ["name", "code"]
    ordering_fields = ["name", "code"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [HasRoleOrPermission("SUPER_ADMIN")]


class DistrictViewSet(viewsets.ModelViewSet):
    queryset = District.objects.select_related("state").all()
    serializer_class = DistrictSerializer
    filterset_fields = ["state", "is_active"]
    search_fields = ["name", "code"]
    ordering_fields = ["name", "code"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [HasRoleOrPermission("SUPER_ADMIN", "STATE_ADMIN")]


class MandalViewSet(viewsets.ModelViewSet):
    queryset = Mandal.objects.select_related("district", "district__state").all()
    serializer_class = MandalSerializer
    filterset_fields = ["district", "district__state", "is_active"]
    search_fields = ["name", "code"]
    ordering_fields = ["name", "code"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [HasRoleOrPermission("SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER")]


class VillageViewSet(viewsets.ModelViewSet):
    queryset = Village.objects.select_related("mandal", "mandal__district").all()
    serializer_class = VillageSerializer
    filterset_fields = ["mandal", "mandal__district", "is_active"]
    search_fields = ["name", "code", "pincode"]
    ordering_fields = ["name", "code"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [
            HasRoleOrPermission(
                "SUPER_ADMIN", "STATE_ADMIN", "DISTRICT_OFFICER", "MANDAL_OFFICER"
            )
        ]


class SystemConfigurationViewSet(viewsets.ModelViewSet):
    queryset = SystemConfiguration.objects.all()
    serializer_class = SystemConfigurationSerializer
    filterset_fields = ["is_public"]
    search_fields = ["key", "description"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [HasRoleOrPermission("SUPER_ADMIN")]
