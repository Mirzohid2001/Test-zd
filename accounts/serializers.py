from django.db import transaction
from django.utils import timezone
from rest_framework import serializers

from accounts.models import AccessRule, AuthToken, Resource, Role, User, UserRole


class RegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = (
            "email",
            "first_name",
            "last_name",
            "patronymic",
            "password",
            "password_confirm",
        )

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Email already registered")
        return value.lower()

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match"})
        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password")
        validated_data.pop("password_confirm")
        user = User(**validated_data)
        user.set_password(password)
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        email = attrs["email"].lower()
        password = attrs["password"]
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            raise serializers.ValidationError("Invalid credentials")
        if not user.is_active:
            raise serializers.ValidationError("User is inactive")
        if not user.check_password(password):
            raise serializers.ValidationError("Invalid credentials")
        attrs["user"] = user
        return attrs


class TokenSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuthToken
        fields = ("key", "expires_at")


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("email", "first_name", "last_name", "patronymic", "is_active", "created_at")
        read_only_fields = ("is_active", "created_at")

    def update(self, instance, validated_data):
        email = validated_data.get("email")
        if email and email.lower() != instance.email:
            if User.objects.exclude(pk=instance.pk).filter(email__iexact=email).exists():
                raise serializers.ValidationError({"email": "Email already in use"})
            instance.email = email.lower()
        for field in ("first_name", "last_name", "patronymic"):
            if field in validated_data:
                setattr(instance, field, validated_data[field])
        instance.save()
        return instance


class PasswordChangeSerializer(serializers.Serializer):
    current_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)
    new_password_confirm = serializers.CharField(write_only=True, min_length=8)

    def validate(self, attrs):
        user = self.context["request"].user
        if not user.check_password(attrs["current_password"]):
            raise serializers.ValidationError({"current_password": "Invalid password"})
        if attrs["new_password"] != attrs["new_password_confirm"]:
            raise serializers.ValidationError({"new_password_confirm": "Passwords do not match"})
        return attrs

    def save(self, **kwargs):
        user = self.context["request"].user
        user.set_password(self.validated_data["new_password"])
        user.save()
        return user


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name", "patronymic", "is_active")


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ("id", "code", "name", "is_admin")


class ResourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resource
        fields = ("id", "code", "name")


class AccessRuleSerializer(serializers.ModelSerializer):
    role = RoleSerializer(read_only=True)
    resource = ResourceSerializer(read_only=True)
    role_id = serializers.PrimaryKeyRelatedField(
        queryset=Role.objects.all(), source="role", write_only=True
    )
    resource_id = serializers.PrimaryKeyRelatedField(
        queryset=Resource.objects.all(), source="resource", write_only=True
    )

    class Meta:
        model = AccessRule
        fields = ("id", "role", "resource", "action", "role_id", "resource_id")


class AssignRoleSerializer(serializers.Serializer):
    role_code = serializers.CharField()

    def validate_role_code(self, value):
        try:
            role = Role.objects.get(code=value)
        except Role.DoesNotExist:
            raise serializers.ValidationError("Role not found")
        self.role = role
        return value

    def save(self, **kwargs):
        user = self.context["user"]
        assignment, _ = UserRole.objects.get_or_create(user=user, role=self.role)
        return assignment


class TokenListSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuthToken
        fields = ("key", "created_at", "expires_at", "revoked_at")

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["is_active"] = instance.is_active
        return data


class BulkRuleUpdateSerializer(serializers.Serializer):
    rules = AccessRuleSerializer(many=True)

    @transaction.atomic
    def update_rules(self):
        AccessRule.objects.all().delete()
        created = []
        for item in self.validated_data["rules"]:
            created.append(
                AccessRule.objects.create(
                    role=item["role"],
                    resource=item["resource"],
                    action=item["action"],
                )
            )
        return created


