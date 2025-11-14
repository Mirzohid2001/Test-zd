import uuid
from datetime import timedelta

from django.db import models
from django.utils import timezone
from django.contrib.auth.hashers import check_password as django_check_password
from django.contrib.auth.hashers import make_password as django_make_password


class User(models.Model):
    email = models.EmailField(unique=True)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    patronymic = models.CharField(max_length=150, blank=True)
    password = models.CharField(max_length=128)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("id",)

    def set_password(self, raw_password: str) -> None:
        self.password = django_make_password(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return django_check_password(raw_password, self.password)

    @property
    def roles(self):
        return [assignment.role for assignment in self.role_assignments.select_related("role")]

    @property
    def is_admin(self) -> bool:
        return any(role.is_admin for role in self.roles)

    def has_permission(self, resource_code: str, action: str) -> bool:
        role_ids = self.role_assignments.values_list("role_id", flat=True)
        if not role_ids:
            return False
        return AccessRule.objects.filter(
            role_id__in=role_ids,
            resource__code=resource_code,
            action=action,
        ).exists()


class Role(models.Model):
    code = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=200)
    is_admin = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("code",)

    def __str__(self) -> str:
        return self.name


class Resource(models.Model):
    code = models.CharField(max_length=150, unique=True)
    name = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("code",)

    def __str__(self) -> str:
        return self.name


class AccessRule(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="rules")
    resource = models.ForeignKey(Resource, on_delete=models.CASCADE, related_name="rules")
    action = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("role__code", "resource__code", "action")
        unique_together = ("role", "resource", "action")

    def __str__(self) -> str:
        return f"{self.role.code}:{self.resource.code}:{self.action}"


class UserRole(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="role_assignments")
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="user_assignments")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("user_id", "role__code")
        unique_together = ("user", "role")


class AuthToken(models.Model):
    key = models.CharField(max_length=64, unique=True, default="")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="tokens")
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ("-created_at",)

    def save(self, *args, **kwargs):
        if not self.key:
            self.key = uuid.uuid4().hex
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(hours=12)
        super().save(*args, **kwargs)

    @property
    def is_active(self) -> bool:
        if self.revoked_at:
            return False
        return self.expires_at > timezone.now()

    def revoke(self) -> None:
        if not self.revoked_at:
            self.revoked_at = timezone.now()
            self.save(update_fields=["revoked_at"])

