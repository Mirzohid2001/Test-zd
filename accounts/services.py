from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from accounts.models import AuthToken, Role, UserRole


def create_token(user, lifetime_hours: int = 12) -> AuthToken:
    token = AuthToken(user=user)
    token.expires_at = timezone.now() + timedelta(hours=lifetime_hours)
    token.save()
    return token


def revoke_token(token: AuthToken) -> None:
    token.revoke()


def revoke_user_tokens(user) -> None:
    now = timezone.now()
    user.tokens.filter(revoked_at__isnull=True, expires_at__gt=now).update(revoked_at=now)


@transaction.atomic
def assign_role(user, role_code: str) -> UserRole:
    role = Role.objects.get(code=role_code)
    assignment, _ = UserRole.objects.get_or_create(user=user, role=role)
    return assignment


def ensure_default_roles() -> None:
    Role.objects.get_or_create(code="user", defaults={"name": "User"})
    Role.objects.get_or_create(code="admin", defaults={"name": "Administrator", "is_admin": True})

