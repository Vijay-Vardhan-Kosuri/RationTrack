from rest_framework.permissions import BasePermission


class HasRoleOrPermission(BasePermission):
    """
    DRF permission class that checks if the authenticated user has any of the
    allowed roles OR a specific granular permission code. Super Admin always passes.
    """

    def __init__(self, *allowed_roles: str, perm_code: str | None = None):
        self.allowed_roles = set(allowed_roles)
        self.perm_code = perm_code

    def __call__(self):
        # Allow DRF to instantiate or use directly as an instance
        return self

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated or not user.is_active:
            return False
        if user.is_super_admin:
            return True
        if self.allowed_roles and user.role_code in self.allowed_roles:
            return True
        if self.perm_code and user.has_perm_code(self.perm_code):
            return True
        return False


def require_roles(*roles: str, perm_code: str | None = None):
    """Factory returning a permission class for DRF @action or ViewSet."""

    class _RolePerm(BasePermission):
        def has_permission(self, request, view):
            user = request.user
            if not user or not user.is_authenticated or not user.is_active:
                return False
            if user.is_super_admin:
                return True
            if roles and user.role_code in roles:
                return True
            if perm_code and user.has_perm_code(perm_code):
                return True
            return False

    return _RolePerm
