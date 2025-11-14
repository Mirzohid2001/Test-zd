from rest_framework.permissions import BasePermission

from accounts.models import User


class IsPostOwnerOrAdmin(BasePermission):
    """
    Объектный уровень доступа: автор поста или админ.
    """

    def has_object_permission(self, request, view, obj):
        user = getattr(request, "user", None)
        if not isinstance(user, User):
            return False
        if user.is_admin:
            return True
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return obj.status == obj.Status.PUBLISHED or obj.author_id == user.id
        return obj.author_id == user.id

