from datetime import datetime
from datetime import timezone as dt_tz

from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView

from apps.accounts.models import User
from apps.accounts.serializers import UserSerializer
from apps.audit.services import record_audit_log
from apps.common.utils import get_client_ip

from .models import LoginHistory, UserSession
from .serializers import (
    ChangePasswordSerializer,
    LoginSerializer,
    LogoutSerializer,
    PasswordResetRequestSerializer,
)


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        ip = get_client_ip()
        ua = (request.META.get("HTTP_USER_AGENT") or "")[:255]
        email = request.data.get("email", "")
        if not serializer.is_valid():
            LoginHistory.objects.create(
                email=email,
                ip_address=ip,
                user_agent=ua,
                succeeded=False,
                failure_reason="Invalid credentials or inactive account",
            )
            return Response(serializer.errors, status=status.HTTP_401_UNAUTHORIZED)

        user = serializer.validated_data["user"]
        refresh = RefreshToken.for_user(user)
        user.last_login_ip = ip
        user.save(update_fields=["last_login_ip"])

        LoginHistory.objects.create(
            user=user,
            email=user.email,
            ip_address=ip,
            user_agent=ua,
            succeeded=True,
        )
        UserSession.objects.create(
            user=user,
            jti=str(refresh["jti"]),
            ip_address=ip,
            user_agent=ua,
            expires_at=datetime.fromtimestamp(refresh["exp"], tz=dt_tz.utc),
        )
        record_audit_log(
            actor=user,
            action="USER_LOGIN",
            target_model="User",
            target_id=str(user.id),
            new_values={"ip_address": ip},
        )
        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_200_OK,
        )


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        refresh_token = serializer.validated_data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                jti = str(token["jti"])
                token.blacklist()
                UserSession.objects.filter(jti=jti, user=request.user).update(
                    is_active=False
                )
            except Exception:
                pass
        record_audit_log(
            actor=request.user,
            action="USER_LOGOUT",
            target_model="User",
            target_id=str(request.user.id),
        )
        return Response(
            {"detail": "Logged out successfully."}, status=status.HTTP_200_OK
        )


class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = request.user
        if not user.check_password(serializer.validated_data["old_password"]):
            return Response(
                {"detail": "Current password is incorrect."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.set_password(serializer.validated_data["new_password"])
        user.save(update_fields=["password"])
        record_audit_log(
            actor=user,
            action="PASSWORD_CHANGED",
            target_model="User",
            target_id=str(user.id),
        )
        return Response({"detail": "Password updated successfully."})


class PasswordResetRequestView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        exists = User.objects.filter(email=email, is_active=True).exists()
        return Response(
            {
                "detail": "If an active account exists for this email, password reset instructions have been queued.",
                "queued": exists,
            }
        )


class LoginHistoryView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        qs = LoginHistory.objects.filter(user=request.user)[:25]
        return Response(
            [
                {
                    "id": item.id,
                    "email": item.email,
                    "ip_address": item.ip_address,
                    "succeeded": item.succeeded,
                    "failure_reason": item.failure_reason,
                    "created_at": item.created_at,
                }
                for item in qs
            ]
        )


class CustomTokenRefreshView(TokenRefreshView):
    pass
