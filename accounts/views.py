from rest_framework import status
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import AccessRule, AuthToken, Resource, Role, User
from accounts.permissions import HasAccessPermission, IsAdminRole, IsAuthenticatedToken
from accounts.serializers import (
    AccessRuleSerializer,
    AssignRoleSerializer,
    BulkRuleUpdateSerializer,
    LoginSerializer,
    PasswordChangeSerializer,
    ProfileSerializer,
    RegistrationSerializer,
    ResourceSerializer,
    RoleSerializer,
    TokenListSerializer,
    TokenSerializer,
)
from accounts.services import assign_role, create_token, revoke_token, revoke_user_tokens


class RegistrationView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        assign_role(user, "user")
        token = create_token(user)
        return Response(
            {
                "user": ProfileSerializer(user).data,
                "token": TokenSerializer(token).data,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        revoke_user_tokens(user)
        token = create_token(user)
        return Response(
            {
                "user": ProfileSerializer(user).data,
                "token": TokenSerializer(token).data,
            }
        )


class LogoutView(APIView):
    permission_classes = [IsAuthenticatedToken]

    def post(self, request):
        token = getattr(request, "auth", None)
        if isinstance(token, AuthToken):
            revoke_token(token)
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProfileView(APIView):
    permission_classes = [IsAuthenticatedToken, HasAccessPermission]
    resource_code = "user_profile"

    def get_required_action(self, request):
        mapping = {
            "GET": "view",
            "PATCH": "update",
            "PUT": "update",
            "DELETE": "delete",
        }
        return mapping.get(request.method)

    def get(self, request):
        return Response(ProfileSerializer(request.user).data)

    def patch(self, request):
        serializer = ProfileSerializer(instance=request.user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def put(self, request):
        serializer = ProfileSerializer(instance=request.user, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request):
        user = request.user
        user.is_active = False
        user.save(update_fields=["is_active"])
        revoke_user_tokens(user)
        return Response(status=status.HTTP_204_NO_CONTENT)


class PasswordChangeView(APIView):
    permission_classes = [IsAuthenticatedToken, HasAccessPermission]
    resource_code = "user_profile"

    def get_required_action(self, request):
        return "update"

    def post(self, request):
        serializer = PasswordChangeSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        revoke_user_tokens(request.user)
        token = create_token(request.user)
        return Response(TokenSerializer(token).data, status=status.HTTP_200_OK)


class TokenHistoryView(APIView):
    permission_classes = [IsAuthenticatedToken, HasAccessPermission]
    resource_code = "user_profile"

    def get_required_action(self, request):
        return "view"

    def get(self, request):
        tokens = request.user.tokens.order_by("-created_at")
        return Response(TokenListSerializer(tokens, many=True).data)


class AccessRuleBulkUpdateView(APIView):
    permission_classes = [IsAuthenticatedToken, IsAdminRole, HasAccessPermission]
    resource_code = "access_rules"

    def get_required_action(self, request):
        return "manage"

    def post(self, request):
        serializer = BulkRuleUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        rules = serializer.update_rules()
        return Response(AccessRuleSerializer(rules, many=True).data, status=status.HTTP_200_OK)


class AccessRuleListCreateView(APIView):
    permission_classes = [IsAuthenticatedToken, IsAdminRole, HasAccessPermission]
    resource_code = "access_rules"

    def get_required_action(self, request):
        return "manage"

    def get(self, request):
        queryset = AccessRule.objects.select_related("role", "resource").all()
        serializer = AccessRuleSerializer(queryset, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = AccessRuleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class AccessRuleDetailView(APIView):
    permission_classes = [IsAuthenticatedToken, IsAdminRole, HasAccessPermission]
    resource_code = "access_rules"

    def get_required_action(self, request):
        return "manage"

    def get_object(self, pk):
        return get_object_or_404(AccessRule, pk=pk)

    def get(self, request, rule_id):
        rule = self.get_object(rule_id)
        serializer = AccessRuleSerializer(rule)
        return Response(serializer.data)

    def put(self, request, rule_id):
        rule = self.get_object(rule_id)
        serializer = AccessRuleSerializer(rule, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def patch(self, request, rule_id):
        rule = self.get_object(rule_id)
        serializer = AccessRuleSerializer(rule, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, rule_id):
        rule = self.get_object(rule_id)
        rule.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class RoleAssignmentView(APIView):
    permission_classes = [IsAuthenticatedToken, IsAdminRole, HasAccessPermission]
    resource_code = "access_rules"

    def get_required_action(self, request):
        return "manage"

    def post(self, request, user_id):
        target_user = get_object_or_404(User, pk=user_id)
        serializer = AssignRoleSerializer(data=request.data, context={"user": target_user})
        serializer.is_valid(raise_exception=True)
        assignment = serializer.save()
        return Response(
            {
                "user_id": assignment.user_id,
                "role_id": assignment.role_id,
                "role_code": assignment.role.code,
            },
            status=status.HTTP_201_CREATED,
        )


class RoleListView(APIView):
    permission_classes = [IsAuthenticatedToken, IsAdminRole, HasAccessPermission]
    resource_code = "access_rules"

    def get_required_action(self, request):
        return "manage"

    def get(self, request):
        roles = Role.objects.all()
        return Response(RoleSerializer(roles, many=True).data)


class ResourceListView(APIView):
    permission_classes = [IsAuthenticatedToken, IsAdminRole, HasAccessPermission]
    resource_code = "access_rules"

    def get_required_action(self, request):
        return "manage"

    def get(self, request):
        resources = Resource.objects.all()
        return Response(ResourceSerializer(resources, many=True).data)
