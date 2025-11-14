from django.db.models import Q
from rest_framework import status
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.permissions import HasAccessPermission, IsAuthenticatedToken
from blog.models import Post
from blog.permissions import IsPostOwnerOrAdmin
from blog.serializers import PostSerializer


class BusinessObjectListView(APIView):
    permission_classes = [IsAuthenticatedToken, HasAccessPermission]
    resource_code = "business_objects"

    def get_required_action(self, request):
        return "view"

    def get(self, request):
        data = [
            {
                "id": 1,
                "name": "Onboarding Course",
                "category": "Education",
                "status": "active",
            },
            {
                "id": 2,
                "name": "Security Checklist",
                "category": "Compliance",
                "status": "draft",
            },
            {
                "id": 3,
                "name": "Incident Report Template",
                "category": "Operations",
                "status": "archived",
            },
        ]
        return Response({"items": data})


class PostListCreateView(APIView):
    permission_classes = [IsAuthenticatedToken, HasAccessPermission]
    resource_code = "blog_posts"

    def get_required_action(self, request):
        return "list" if request.method == "GET" else "create"

    def get(self, request):
        user = request.user
        queryset = Post.objects.all() if user.is_admin else Post.objects.filter(
            Q(status=Post.Status.PUBLISHED) | Q(author=user)
        ).distinct()
        serializer = PostSerializer(queryset, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = PostSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class PostDetailView(APIView):
    permission_classes = [IsAuthenticatedToken, HasAccessPermission, IsPostOwnerOrAdmin]
    resource_code = "blog_posts"
    action_map = {
        "GET": "retrieve",
        "PUT": "update",
        "PATCH": "update",
        "DELETE": "delete",
    }

    def get_required_action(self, request):
        return self.action_map.get(request.method)

    def get_object(self, request, post_id):
        post = get_object_or_404(Post, pk=post_id)
        self.check_object_permissions(request, post)
        return post

    def get(self, request, post_id):
        post = self.get_object(request, post_id)
        serializer = PostSerializer(post)
        return Response(serializer.data)

    def put(self, request, post_id):
        post = self.get_object(request, post_id)
        serializer = PostSerializer(post, data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def patch(self, request, post_id):
        post = self.get_object(request, post_id)
        serializer = PostSerializer(
            post,
            data=request.data,
            partial=True,
            context={"request": request},
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, post_id):
        post = self.get_object(request, post_id)
        post.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
