from django.db import transaction

from accounts.models import AccessRule, Resource
from accounts.services import ensure_default_roles


@transaction.atomic
def setup_defaults(sender, **kwargs):
    ensure_default_roles()
    resources = [
        ("user_profile", "User Profile"),
        ("access_rules", "Access Rule Management"),
        ("business_objects", "Business Objects"),
        ("blog_posts", "Blog Posts"),
    ]
    resource_map = {}
    for code, name in resources:
        resource, _ = Resource.objects.get_or_create(code=code, defaults={"name": name})
        resource_map[code] = resource
    role_model = sender.get_model("Role")
    role_user = role_model.objects.get(code="user")
    role_admin = role_model.objects.get(code="admin")
    default_rules = [
        (role_user, resource_map["user_profile"], "view"),
        (role_user, resource_map["user_profile"], "update"),
        (role_user, resource_map["user_profile"], "delete"),
        (role_user, resource_map["business_objects"], "view"),
        (role_user, resource_map["blog_posts"], "list"),
        (role_user, resource_map["blog_posts"], "retrieve"),
        (role_user, resource_map["blog_posts"], "create"),
        (role_user, resource_map["blog_posts"], "update"),
        (role_user, resource_map["blog_posts"], "delete"),
        (role_admin, resource_map["user_profile"], "view"),
        (role_admin, resource_map["user_profile"], "update"),
        (role_admin, resource_map["user_profile"], "delete"),
        (role_admin, resource_map["access_rules"], "manage"),
        (role_admin, resource_map["business_objects"], "view"),
        (role_admin, resource_map["blog_posts"], "list"),
        (role_admin, resource_map["blog_posts"], "retrieve"),
        (role_admin, resource_map["blog_posts"], "create"),
        (role_admin, resource_map["blog_posts"], "update"),
        (role_admin, resource_map["blog_posts"], "delete"),
    ]
    for role, resource, action in default_rules:
        AccessRule.objects.get_or_create(role=role, resource=resource, action=action)

