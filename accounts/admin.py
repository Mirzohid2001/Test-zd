from django.contrib import admin

from accounts.models import AccessRule, AuthToken, Resource, Role, User, UserRole


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ("email", "first_name", "last_name", "is_active", "is_staff", "created_at")
    search_fields = ("email", "first_name", "last_name")
    list_filter = ("is_active", "is_staff")


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "is_admin")
    search_fields = ("code", "name")


@admin.register(Resource)
class ResourceAdmin(admin.ModelAdmin):
    list_display = ("code", "name")
    search_fields = ("code", "name")


@admin.register(AccessRule)
class AccessRuleAdmin(admin.ModelAdmin):
    list_display = ("role", "resource", "action")
    list_filter = ("role", "resource")
    search_fields = ("role__code", "resource__code", "action")


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "created_at")
    list_filter = ("role",)
    search_fields = ("user__email", "role__code")


@admin.register(AuthToken)
class AuthTokenAdmin(admin.ModelAdmin):
    list_display = ("user", "key", "created_at", "expires_at", "revoked_at")
    search_fields = ("user__email", "key")
    list_filter = ("revoked_at",)
