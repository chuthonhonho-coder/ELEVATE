from rest_framework import serializers
from .models import (
    CustomUser, Article, Category, Comment, CommentLike, Report,
    Tag, ArticleImage, Image
)

# ------------------ User ------------------
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ["id", "username", "email", "role"]

# ------------------ Category ------------------
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]

# ------------------ Tag ------------------
class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ["id", "tag_name"]

# ------------------ Image ------------------
class ImageSerializer(serializers.ModelSerializer):
    uploaded_by = UserSerializer(read_only=True)

    class Meta:
        model = Image
        fields = ["id", "file_path", "uploaded_by", "upload_date", "description", "image_type"]

# ------------------ Article_Image ------------------
class ArticleImageSerializer(serializers.ModelSerializer):
    image = ImageSerializer(read_only=True)

    class Meta:
        model = ArticleImage
        fields = ["id", "image", "is_thumbnail", "display_order"]

# ------------------ Comment ------------------
class CommentSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    replies = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = ["id", "user", "content", "created_at", "parent", "replies"]

    def get_replies(self, obj):
        replies = obj.replies.filter(is_active=True)
        return CommentSerializer(replies, many=True).data

# ------------------ Report ------------------
class ReportSerializer(serializers.ModelSerializer):
    comment = CommentSerializer(read_only=True)
    user = UserSerializer(read_only=True)
    handler = UserSerializer(read_only=True, source="handler_id")

    class Meta:
        model = Report
        fields = ["id", "comment", "user", "reason", "is_resolved", "created_at", "handler", "action_taken"]

# ------------------ Article ------------------
class ArticleSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    images = ArticleImageSerializer(source="article_image_set", many=True, read_only=True)
    comments = CommentSerializer(many=True, read_only=True)

    class Meta:
        model = Article
        fields = [
            "id", "title", "slug", "content", "author", "category",
            "tags", "images", "comments", "created_at", "updated_at"
        ]
