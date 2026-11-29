from rest_framework.permissions import BasePermission


def get_user_role(user) -> str:
    if not user or not user.is_authenticated:
        return "anonymous"
    if user.is_superuser or user.groups.filter(name="admin").exists():
        return "admin"
    if user.groups.filter(name="technician").exists():
        return "technician"
    return "auditor"


class IsAuditorOrAbove(BasePermission):
    """Allows Auditor, Technician, and Admin."""
    def has_permission(self, request, view):
        return get_user_role(request.user) in ("auditor", "technician", "admin")


class IsTechnicianOrAdmin(BasePermission):
    """Allows Technician and Admin (blocks Auditor)."""
    def has_permission(self, request, view):
        return get_user_role(request.user) in ("technician", "admin")


class IsAdminRole(BasePermission):
    """Allows Admin only."""
    def has_permission(self, request, view):
        return get_user_role(request.user) == "admin"
