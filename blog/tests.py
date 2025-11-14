from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.models import Role, User
from accounts.services import assign_role, create_token, ensure_default_roles
from blog.models import Post


class PostCrudTests(APITestCase):
    def setUp(self):
        ensure_default_roles()
        self.user = User.objects.create(
            email="author@example.com",
            first_name="Author",
            last_name="User",
        )
        self.user.set_password("AuthorPass123")
        self.user.save()
        assign_role(self.user, "user")
        self.token = create_token(self.user)

    def auth(self, token):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {token.key}")

    def test_user_can_create_post(self):
        self.auth(self.token)
        payload = {
            "title": "Первый пост",
            "content": "Контент поста",
            "status": Post.Status.DRAFT,
        }
        response = self.client.post(reverse("posts-list"), payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Post.objects.filter(author=self.user).count(), 1)

    def test_user_list_includes_published_and_own_drafts(self):
        self.auth(self.token)
        Post.objects.create(author=self.user, title="Мой черновик", content="...", status=Post.Status.DRAFT)
        other = User.objects.create(
            email="other@example.com",
            first_name="Other",
            last_name="User",
        )
        assign_role(other, "user")
        Post.objects.create(author=other, title="Чужой черновик", content="...", status=Post.Status.DRAFT)
        Post.objects.create(author=other, title="Опубликованный", content="...", status=Post.Status.PUBLISHED)
        response = self.client.get(reverse("posts-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        titles = {item["title"] for item in response.data}
        self.assertIn("Мой черновик", titles)
        self.assertIn("Опубликованный", titles)
        self.assertNotIn("Чужой черновик", titles)

    def test_user_cannot_update_others_post(self):
        self.auth(self.token)
        other = User.objects.create(
            email="other2@example.com",
            first_name="Other",
            last_name="User",
        )
        assign_role(other, "user")
        post = Post.objects.create(author=other, title="Чужой пост", content="...", status=Post.Status.PUBLISHED)
        response = self.client.patch(
            reverse("posts-detail", args=[post.id]),
            {"title": "Новый заголовок"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        post.refresh_from_db()
        self.assertEqual(post.title, "Чужой пост")

    def test_admin_can_update_any_post(self):
        admin = User.objects.create(
            email="admin@example.com",
            first_name="Admin",
            last_name="User",
        )
        admin.set_password("AdminPass123")
        admin.save()
        assign_role(admin, "admin")
        admin_token = create_token(admin)
        post = Post.objects.create(author=self.user, title="Пост автора", content="...", status=Post.Status.PUBLISHED)
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {admin_token.key}")
        response = self.client.patch(
            reverse("posts-detail", args=[post.id]),
            {"title": "Обновлено админом"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        post.refresh_from_db()
        self.assertEqual(post.title, "Обновлено админом")
