from rest_framework.exceptions import NotAuthenticated
from rest_framework.permissions import BasePermission

from accounts.models import User


class IsAuthenticatedToken(BasePermission):
    def has_permission(self, request, view):
        user = getattr(request, "user", None)
        token = getattr(request, "auth", None)
        if not isinstance(user, User) or token is None:
            raise NotAuthenticated()
        if not user.is_active:
            raise NotAuthenticated("User inactive")
        return True


class HasAccessPermission(BasePermission):
    def has_permission(self, request, view):
        user = getattr(request, "user", None)
        if not isinstance(user, User):
            return False
        resource_code = getattr(view, "resource_code", None)
        action_getter = getattr(view, "get_required_action", None)
        action = action_getter(request) if callable(action_getter) else getattr(view, "required_action", None)
        if not resource_code or not action:
            return True
        return user.has_permission(resource_code, action)


class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        user = getattr(request, "user", None)
        if not isinstance(user, User):
            return False
        return user.is_admin or user.is_staff

