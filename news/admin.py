from django.contrib import admin
from django.utils.html import format_html
from .models import (
    CustomUser, Author, Category, Article,
    NewsArticle, KnowledgeArticle, AboutArticle,
    Comment, CommentLike, Report
)


# ------------------ Comment ------------------
@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "content", "is_active", "created_at")
    actions = ["delete_comment"]

    def delete_comment(self, request, queryset):
        for comment in queryset:
            comment.soft_delete()
    delete_comment.short_description = "Xóa comment (soft delete + cập nhật vi phạm)"

    def has_module_permission(self, request):
        return False


# ------------------ User ------------------
@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    list_display = ("username", "email", "is_active", "violation_count")

    def has_module_permission(self, request):
        return False


# ------------------ Report ------------------
@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ("id", "comment_link", "user_link", "reason", "is_resolved", "created_at")
    list_filter = ("is_resolved", "created_at")
    search_fields = ("reason", "comment__content", "user__username")
    actions = ["delete_reported_comment", "mark_as_resolved"]

    def comment_link(self, obj):
        url = f"/admin/news/comment/{obj.comment.id}/change/"
        return format_html('<a href="{}">Xem</a>', url)
    comment_link.short_description = "Comment bị báo cáo"

    def user_link(self, obj):
        url = f"/admin/news/customuser/{obj.user.id}/change/"
        return format_html('<a href="{}">{}</a>', url, obj.user.username)
    user_link.short_description = "Người báo cáo"

    def delete_reported_comment(self, request, queryset):
        count = 0
        for report in queryset:
            if report.comment:
                report.comment.delete()
                count += 1
        self.message_user(request, f"Đã xóa {count} comment vi phạm.")
    delete_reported_comment.short_description = "Xóa comment vi phạm"

    def mark_as_resolved(self, request, queryset):
        updated = queryset.update(is_resolved=True)
        self.message_user(request, f"Đã đánh dấu {updated} report là đã xử lý.")
    mark_as_resolved.short_description = "Đánh dấu đã xử lý"


# ------------------ Other models ------------------
admin.site.register(Author)
admin.site.register(Category)


# ------------------ Comment Like ------------------
@admin.register(CommentLike)
class CommentLikeAdmin(admin.ModelAdmin):
    list_display = ("id", "comment", "user")

    def has_module_permission(self, request):
        return False


# ------------------ Custom Article menus theo Category ------------------
class BaseArticleAdmin(admin.ModelAdmin):
    fields = ("title", "content", "image", "author")
    list_display = ("id", "title", "created_at")
    category_slug = None

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if self.category_slug:
            return qs.filter(category__slug=self.category_slug)
        return qs

    def save_model(self, request, obj, form, change):
        if self.category_slug:
            from .models import Category
            obj.category = Category.objects.get(slug=self.category_slug)
        super().save_model(request, obj, form, change)


@admin.register(NewsArticle)
class NewsArticleAdmin(BaseArticleAdmin):
    category_slug = "news"


@admin.register(KnowledgeArticle)
class KnowledgeArticleAdmin(BaseArticleAdmin):
    category_slug = "knowledge"


@admin.register(AboutArticle)
class AboutArticleAdmin(BaseArticleAdmin):
    category_slug = "about"
