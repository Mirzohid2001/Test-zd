from django.urls import path

from accounts.views import (
    AccessRuleBulkUpdateView,
    AccessRuleDetailView,
    AccessRuleListCreateView,
    LoginView,
    LogoutView,
    PasswordChangeView,
    ProfileView,
    RegistrationView,
    RoleAssignmentView,
    RoleListView,
    ResourceListView,
    TokenHistoryView,
)

urlpatterns = [
    path("auth/register/", RegistrationView.as_view(), name="register"),
    path("auth/login/", LoginView.as_view(), name="login"),
    path("auth/logout/", LogoutView.as_view(), name="logout"),
    path("auth/password/", PasswordChangeView.as_view(), name="password-change"),
    path("auth/tokens/", TokenHistoryView.as_view(), name="token-history"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("access/rules/bulk/", AccessRuleBulkUpdateView.as_view(), name="rules-bulk"),
    path("access/rules/", AccessRuleListCreateView.as_view(), name="rules-list"),
    path("access/rules/<int:rule_id>/", AccessRuleDetailView.as_view(), name="rules-detail"),
    path("access/roles/", RoleListView.as_view(), name="roles-list"),
    path("access/resources/", ResourceListView.as_view(), name="resources-list"),
    path("access/users/<int:user_id>/roles/", RoleAssignmentView.as_view(), name="role-assign"),
]

