import uuid
import hashlib
from django.db import models
from django.conf import settings
from django.utils.text import slugify
from django.http import HttpResponseForbidden

# ------------------ User ------------------
ROLE_CHOICES = [
    ("poster", "Người đăng bài"),
    ("comment_mod", "Quản lý bình luận"),
    ("admin", "Quản trị viên"),
]

STATUS_CHOICES = [
    ("active", "Hoạt động"),
    ("inactive", "Tạm khóa"),
]

class CustomUser(models.Model):
    username = models.CharField(max_length=30, unique=True)
    email = models.EmailField(max_length=50, unique=True)
    password = models.CharField(max_length=128)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="poster")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="active")
    violation_count = models.IntegerField(default=0)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)

    def set_password(self, raw_password):
        self.password = hashlib.sha256(raw_password.encode()).hexdigest()

    def check_password(self, raw_password):
        return self.password == hashlib.sha256(raw_password.encode()).hexdigest()

    def __str__(self):
        return self.username


# ------------------ Permissions decorator ------------------
def role_required(*allowed_roles):
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return HttpResponseForbidden("Bạn cần đăng nhập")
            if request.user.role not in allowed_roles:
                return HttpResponseForbidden("Bạn không có quyền")
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


# ------------------ Tag ------------------
class Tag(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


# ------------------ Category ------------------
class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.name


# ------------------ Article ------------------
class Article(models.Model):
    title = models.CharField("Tiêu đề", max_length=200)
    slug = models.SlugField(unique=True, blank=True)
    content = models.TextField("Nội dung")
    created_at = models.DateTimeField("Ngày tạo", auto_now_add=True)
    updated_at = models.DateTimeField("Cập nhật", auto_now=True)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, verbose_name="Tác giả")
    category = models.ForeignKey(Category, on_delete=models.CASCADE, verbose_name="Danh mục")
    note = models.TextField(blank=True, null=True, default="")
    image = models.ImageField("Ảnh đại diện", upload_to="articles/", blank=True, null=True)
    banner_image = models.ImageField("Ảnh tiêu đề", upload_to="articles/", null=True, blank=True)
    approved = models.BooleanField(default=False)
    status = models.CharField(
        max_length=20,
        choices=[
            ('draft', 'Nháp'),
            ('check', 'Check lại'),
            ('checked', 'Đã check')
        ],
        default='draft')
    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.title)
            slug = base_slug
            counter = 1
            while Article.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-created_at']


# Proxy models
class NewsArticle(Article):
    class Meta:
        proxy = True
        verbose_name = "Tin tức – Sự kiện"
        verbose_name_plural = "Tin tức – Sự kiện"

class KnowledgeArticle(Article):
    class Meta:
        proxy = True
        verbose_name = "Kiến thức về bóng rổ"
        verbose_name_plural = "Kiến thức về bóng rổ"

class AboutArticle(Article):
    class Meta:
        proxy = True
        verbose_name = "Về chúng tôi"
        verbose_name_plural = "Về chúng tôi"


# ------------------ Comment ------------------
class Comment(models.Model):
    article = models.ForeignKey(Article, related_name="comments", on_delete=models.CASCADE)
    user = models.ForeignKey('CustomUser', on_delete=models.CASCADE)  # trỏ trực tiếp
    content = models.TextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    parent = models.ForeignKey("self", null=True, blank=True, related_name="replies", on_delete=models.CASCADE)

    class Meta:
        # Sắp xếp theo created_at giảm dần (descending), đảm bảo Mới nhất ở trên cùng
        ordering = ['-created_at']
    def __str__(self):
        return f"{self.user.username} - {self.content[:20]}"

    def soft_delete(self):
        self.is_active = False
        self.save()
        self.user.violation_count += 1
        if self.user.violation_count >= 3:
            self.user.status = "inactive"
        self.user.save()


# ------------------ Comment Like ------------------
class CommentLike(models.Model):
    comment = models.ForeignKey(Comment, related_name="likes", on_delete=models.CASCADE)
    user = models.ForeignKey('CustomUser', on_delete=models.CASCADE)  # trỏ trực tiếp
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("comment", "user")

    def __str__(self):
        return f"{self.user.username} thích bình luận {self.comment.id}"
#BÀI ĐÃ LƯU
class SavedArticle(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="saved_articles")
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="saved_by")
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "article")  # Tránh lưu trùng

    def __str__(self):
        return f"{self.user.username} lưu {self.article.title}"
#XEM
class ViewedArticle(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="views")
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="viewed_by")
    viewed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} đã xem {self.article.title}"


# ------------------ Report ------------------
class Report(models.Model):
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name="reports")
    user = models.ForeignKey('CustomUser', on_delete=models.CASCADE)  # trỏ trực tiếp
    reason = models.TextField(blank=True, null=True, default="")
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    handler = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="reports_handled")
    action_taken_choices = [
        ("keep", "Giữ nguyên"),
        ("delete", "Xóa"),
        ("warn", "Cảnh cáo")
    ]
    action_taken = models.CharField(max_length=20, choices=action_taken_choices, blank=True, null=True, default="keep")

    def __str__(self):
        return f"Report by {self.user.username} on comment {self.comment.id}"


# ------------------ Article Image ------------------
class ArticleImage(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE)
    image = models.ImageField(upload_to="articles/multi/")
    is_thumbnail = models.BooleanField(default=False)
    display_order = models.IntegerField(null=True, blank=True, default=0)

    def __str__(self):
        return f"{self.article.title} - Image {self.id}"


# ------------------ Image ------------------
class Image(models.Model):
    IMAGE_TYPE_CHOICES = [
        ('thumbnail', 'Ảnh đại diện'),
        ('content', 'Ảnh nội dung'),
        ('banner', 'Ảnh banner'),
        ('other', 'Khác')
    ]

    image_id = models.CharField("Mã ảnh", max_length=50, primary_key=True)
    file_path = models.ImageField("Đường dẫn ảnh", upload_to="images/")
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, limit_choices_to={'role__in': ['poster', 'admin']})
    upload_date = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True, null=True, default="")
    image_type = models.CharField(max_length=20, choices=IMAGE_TYPE_CHOICES, default="other")

    def save(self, *args, **kwargs):
        if not self.image_id:
            self.image_id = f"IMG_{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.image_id} - {self.image_type}"


# ------------------ Note ------------------
class Note(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='notes')
    title = models.CharField(max_length=200)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
