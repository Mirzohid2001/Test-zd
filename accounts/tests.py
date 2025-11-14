from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import AccessRule, Resource, Role, User, UserRole
from accounts.services import assign_role, create_token, ensure_default_roles


class RegistrationTests(APITestCase):
    def test_registration_creates_user_and_token(self):
        payload = {
            "email": "test@example.com",
            "first_name": "Test",
            "last_name": "User",
            "patronymic": "",
            "password": "SuperSecret1",
            "password_confirm": "SuperSecret1",
        }
        response = self.client.post(reverse("register"), payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertIn("token", response.data)
        self.assertEqual(User.objects.count(), 1)
        user = User.objects.get()
        self.assertTrue(user.check_password("SuperSecret1"))
        self.assertTrue(
            UserRole.objects.filter(user=user, role__code="user").exists(),
            "User should receive default role",
        )


class AuthenticationFlowTests(APITestCase):
    def setUp(self):
        ensure_default_roles()
        self.user = User.objects.create(
            email="member@example.com",
            first_name="Member",
            last_name="User",
            patronymic="",
        )
        self.user.set_password("MyStrongPass1")
        self.user.save()
        assign_role(self.user, "user")

    def test_login_returns_token(self):
        response = self.client.post(
            reverse("login"),
            {"email": "member@example.com", "password": "MyStrongPass1"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("token", response.data)

    def test_logout_revokes_token(self):
        token = create_token(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")
        response = self.client.post(reverse("logout"))
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        token.refresh_from_db()
        self.assertIsNotNone(token.revoked_at)


class AccessControlTests(APITestCase):
    def setUp(self):
        ensure_default_roles()
        self.user = User.objects.create(
            email="viewer@example.com",
            first_name="Viewer",
            last_name="User",
            patronymic="",
        )
        self.user.set_password("ViewPass123")
        self.user.save()
        assign_role(self.user, "user")
        self.token = create_token(self.user)

    def test_unauthenticated_request_returns_401(self):
        response = self.client.get("/objects/")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authorized_user_can_view_business_objects(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        response = self.client.get("/objects/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("items", response.data)

    def test_user_without_permission_gets_403(self):
        restricted_role, _ = Role.objects.get_or_create(code="restricted", defaults={"name": "Restricted"})
        resource = Resource.objects.get(code="business_objects")
        AccessRule.objects.filter(role__code="user", resource=resource).delete()
        UserRole.objects.filter(user=self.user).delete()
        UserRole.objects.create(user=self.user, role=restricted_role)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")
        response = self.client.get("/objects/")
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

# Create your tests here.
