from django.urls import path

from .views import (
    ChangePasswordView,
    CustomTokenRefreshView,
    LoginHistoryView,
    LoginView,
    LogoutView,
    PasswordResetRequestView,
)

urlpatterns = [
    path("login/", LoginView.as_view(), name="auth-login"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("refresh/", CustomTokenRefreshView.as_view(), name="auth-refresh"),
    path("change-password/", ChangePasswordView.as_view(), name="auth-change-password"),
    path(
        "password-reset/",
        PasswordResetRequestView.as_view(),
        name="auth-password-reset",
    ),
    path("login-history/", LoginHistoryView.as_view(), name="auth-login-history"),
]
