from rest_framework import serializers

from blog.models import Post


class PostSerializer(serializers.ModelSerializer):
    author_id = serializers.IntegerField(source="author.id", read_only=True)
    author_email = serializers.EmailField(source="author.email", read_only=True)

    class Meta:
        model = Post
        fields = (
            "id",
            "title",
            "content",
            "status",
            "author_id",
            "author_email",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "author_id", "author_email", "created_at", "updated_at")

    def create(self, validated_data):
        request = self.context["request"]
        validated_data["author"] = request.user
        return super().create(validated_data)

    def validate_title(self, value):
        if len(value.strip()) < 3:
            raise serializers.ValidationError("Title is too short")
        return value

