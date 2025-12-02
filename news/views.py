from django.contrib import messages
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseForbidden, JsonResponse
from django import forms
from django.core.paginator import Paginator

from .models import CustomUser, Article, Comment, CommentLike, Report, ArticleImage,Category
from .forms import CustomUserCreationForm


import hashlib
from django.shortcuts import render, redirect
from django.http import HttpResponseForbidden
from .models import CustomUser
from .forms import CustomUserCreationForm

from .forms import AddUserForm
from .models import CustomUser

# ------------------ Decorators ------------------
def login_required(view_func):
    def wrapper(request, *args, **kwargs):
        user_id = request.session.get("user_id")
        if not user_id:
            return redirect(f"/login/?next={request.path}")
        try:
            user = CustomUser.objects.get(id=user_id)
        except CustomUser.DoesNotExist:
            request.session.flush()
            return redirect(f"/login/?next={request.path}")

        if user.status != "active":
            # Nếu bị tạm khóa
            return HttpResponseForbidden("Tài khoản bị tạm khóa, không thể thao tác")

        request.user = user
        return view_func(request, *args, **kwargs)
    return wrapper

def role_required(*allowed_roles):
    """
    Chỉ cho phép user có role trong allowed_roles truy cập.
    """

    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            user_id = request.session.get("user_id")
            if not user_id:
                return redirect(f"/login/?next={request.path}")

            try:
                user = CustomUser.objects.get(id=user_id)
            except CustomUser.DoesNotExist:
                request.session.flush()
                return redirect(f"/login/?next={request.path}")

            if user.role not in allowed_roles:
                return HttpResponseForbidden("Bạn không có quyền truy cập trang này")

            request.user = user
            return view_func(request, *args, **kwargs)

        return wrapper

    return decorator
# ------------------ Tạo ng dùng cho trang quản trị ------------------
@login_required
@role_required("admin")
def add_user(request):
    admin_user = request.user

    if request.method == "POST":
        form = AddUserForm(request.POST, request.FILES)  # nhớ request.FILES để upload avatar

        if form.is_valid():
            form.save()
            return redirect('admin_dashboard')
        else:
            print(form.errors)
    else:
        form = AddUserForm()  # <--- Khởi tạo form mới cho GET request

    return render(request, 'add_user.html', {'form': form, 'session_user': admin_user})

#DANH SÁCH USER TRANG QUẢN TRỊ
@login_required
@role_required("admin")
def user_management(request):
    print("VIEW RUNNING")
    admin_user = request.user

    # Lọc user theo role
    allowed_roles = ['admin', 'comment_mod', 'poster']
    users = CustomUser.objects.filter(role__in=allowed_roles).order_by('-id')

    print("USERS COUNT:", users.count())
    return render(request, 'admin_dashboard.html', {
        'users': users,
        'session_user': admin_user
    })

#Tạm khóa và xóa ng dùng
@login_required
@role_required("admin")
def delete_user(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    user.delete()
    messages.success(request, f"Đã xóa user {user.username}")
    return redirect("admin_dashboard")


@login_required
@role_required("admin")
def toggle_user_status(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    if user.status == "active":
        user.status = "inactive"
    else:
        user.status = "active"
    user.save()
    messages.success(request, f"Đã cập nhật trạng thái user {user.username} thành {user.status}")
    return redirect("admin_dashboard")

# ------------------ NGƯỜI BÌNH THƯỜNG ĐĂNG NHẬP/ KÍ ------------------
def register(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()   # tự hash password trong form
            request.session["user_id"] = user.id  # auto login sau khi đăng ký
            return redirect("/")  # chuyển thẳng tới index
    else:
        form = CustomUserCreationForm()
    return render(request, "register.html", {"form": form})

def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        hashed = hashlib.sha256(password.encode("utf-8")).hexdigest()

        try:
            user = CustomUser.objects.get(username=username, password=hashed)
            request.session["user_id"] = user.id
            return redirect("index")  # trang chủ
        except CustomUser.DoesNotExist:
            error = "Tên đăng nhập hoặc mật khẩu không đúng"
            return render(request, "login.html", {"error": error})

    return render(request, "login.html")

# views.py
from django.shortcuts import redirect

def logout_view(request):
    # Xóa tất cả session để đăng xuất
    request.session.flush()
    # Tạo session mới rỗng (tùy chọn, để tránh lỗi session cũ)
    request.session.create()
    # Redirect về trang chủ
    return redirect('index')  # hoặc redirect('/') nếu URL name là '/'
#QUên mật khẩu
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
import hashlib
def forgot_password(request):
    show_reset_form = False
    user = None

    if request.method == "POST":
        if "email_submit" in request.POST:
            email = (request.POST.get("email") or "").strip()
            if not email:
                messages.error(request, "Vui lòng nhập email")
            else:
                try:
                    user = CustomUser.objects.get(email=email)
                    request.session['reset_user_id'] = user.id
                    show_reset_form = True
                except CustomUser.DoesNotExist:
                    messages.error(request, "Email không tồn tại")

        elif "reset_submit" in request.POST:
            user_id = request.session.get('reset_user_id')
            if not user_id:
                messages.error(request, "Vui lòng nhập email trước")
                return redirect("forgot_password")

            user = get_object_or_404(CustomUser, id=user_id)
            new_password = (request.POST.get("new_password") or "").strip()
            confirm_password = (request.POST.get("confirm_password") or "").strip()

            if not new_password or not confirm_password:
                messages.error(request, "Vui lòng điền đủ các trường")
                show_reset_form = True
            elif new_password != confirm_password:
                messages.error(request, "Mật khẩu mới và xác nhận không khớp")
                show_reset_form = True
            else:
                hashed = hashlib.sha256(new_password.encode("utf-8")).hexdigest()
                user.password = hashed
                user.save()
                request.session.pop('reset_user_id', None)
                messages.success(request, "Đổi mật khẩu thành công! Hãy đăng nhập với mật khẩu mới")
                return redirect("login")

    return render(request, "forgot_password.html", {
        "show_reset_form": show_reset_form,
        "user": user
    })

#TRANG PROFILE
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse, HttpResponseForbidden
from django.utils import timezone
from .models import SavedArticle, ViewedArticle, Article, CustomUser

def profile_view(request, user_id=None):
    """
    Nếu user_id được truyền (ví dụ admin xem profile người khác), lấy user đó.
    Nếu không, lấy user từ session (user đang login).
    """
    if user_id:  # admin hoặc xem profile cụ thể
        user_instance = get_object_or_404(CustomUser, id=user_id)
    else:  # user bình thường
        session_user_id = request.session.get('user_id')
        if not session_user_id:
            return HttpResponseForbidden("Bạn cần đăng nhập để xem trang này.")
        user_instance = get_object_or_404(CustomUser, id=session_user_id)
    # Lấy bài đã lưu
    saved = SavedArticle.objects.filter(user=user_instance).select_related("article").order_by("-saved_at")

    # Lấy bài đã xem
    viewed = ViewedArticle.objects.filter(user=user_instance).select_related("article").order_by("-viewed_at")[:5]

    return render(request, "profile.html", {
        "user_instance": user_instance,
        "saved_articles": saved,
        "viewed_articles": viewed,
    })

#ỏổi mật khẩu
import hashlib

import hashlib

def change_password(request):
    user_id = request.session.get("user_id")
    user = get_object_or_404(CustomUser, id=user_id)

    if request.method == "POST":
        old_password = (request.POST.get("old_password") or "").strip()
        new_password = (request.POST.get("new_password") or "").strip()
        confirm_password = (request.POST.get("confirm_password") or "").strip()

        if not old_password or not new_password or not confirm_password:
            messages.error(request, "Vui lòng điền đủ các trường")
            return redirect("profile", user_id=user_id)

        old_hashed = hashlib.sha256(old_password.encode("utf-8")).hexdigest()
        if user.password != old_hashed:
            messages.error(request, "Mật khẩu cũ không đúng")
            return redirect("profile", user_id=user_id)

        if new_password != confirm_password:
            messages.error(request, "Mật khẩu mới và xác nhận không khớp")
            return redirect("profile", user_id=user_id)

        new_hashed = hashlib.sha256(new_password.encode("utf-8")).hexdigest()
        user.password = new_hashed
        user.save()

        messages.success(request, "Đổi mật khẩu thành công!")
        return redirect("profile", user_id=user_id)

    # Nếu GET, có thể redirect về profile luôn
    return redirect("profile", user_id=user_id)


def toggle_save_article(request, article_id):
    # Lấy user từ session
    session_user_id = request.session.get('user_id')
    if not session_user_id:
        return JsonResponse({"error": "not_authenticated"}, status=403)

    user_instance = get_object_or_404(CustomUser, id=session_user_id)
    article = get_object_or_404(Article, id=article_id).order_by(-'created_at')

    # Toggle lưu bài
    saved, created = SavedArticle.objects.get_or_create(
        user=user_instance,
        article=article
    )

    if not created:
        saved.delete()
        return JsonResponse({"saved": False})
    print("Session user_id:", request.session.get('user_id'))
    return JsonResponse({"saved": True})

# ------------------ Trang chính ------------------
def index(request):
    user = None
    user_id = request.session.get("user_id")
    if user_id:
        user = CustomUser.objects.get(id=user_id)
    return render(request, "index.html", {"user": user})

# ------------------ WEB PAGES ------------------
from django.shortcuts import get_object_or_404, render
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from .models import Article, Comment, CustomUser, ViewedArticle, SavedArticle

# ------------------ WEB PAGES ------------------
def article_detail(request, slug):
    article = get_object_or_404(Article, slug=slug)
    comments = article.comments.filter(parent__isnull=True)
    # Session-based user
    session_user_id = request.session.get('user_id')
    user_instance = None
    saved_article_ids = []

    if session_user_id:
        try:
            user_instance = CustomUser.objects.get(id=session_user_id)

            # Lưu hoặc update ViewedArticle
            viewed, created = ViewedArticle.objects.get_or_create(
                user=user_instance,
                article=article
            )
            if not created:
                viewed.viewed_at = timezone.now()
                viewed.save()

            # Lấy danh sách article đã lưu của user
            saved_article_ids = list(SavedArticle.objects.filter(user=user_instance)
                                     .values_list('article_id', flat=True))
        except CustomUser.DoesNotExist:
            user_instance = None

    return render(request, "article_detail.html", {
        "article": article,
        "comments": comments,
        "user_instance": user_instance,
        "saved_article_ids": saved_article_ids
    })
#NÚT LƯU/ BỎ LƯU
def toggle_save_article(request, article_id):
    session_user_id = request.session.get("user_id")

    if not session_user_id:
        messages.error(request, "Bạn cần đăng nhập để lưu bài!")
        return redirect("login")

    user = CustomUser.objects.get(id=session_user_id)
    article = get_object_or_404(Article, id=article_id)

    saved, created = SavedArticle.objects.get_or_create(
        user=user,
        article=article
    )

    if not created:
        saved.delete()
        messages.info(request, "Đã bỏ lưu bài viết.")
    else:
        messages.success(request, "Đã lưu bài viết.")

    return redirect("article_detail", slug=article.slug)
#TRANG
def about_view(request):
    return render(request, "about.html")

def popup_fragment(request):
    return render(request, "popup.html")

def news_list(request):
    news_articles = Article.objects.filter(
        category__slug="tin-tuc-su-kien",
        approved=True
    ).order_by('-created_at')

    paginator = Paginator(news_articles, 5)
    page_number = request.GET.get('page')
    articles = paginator.get_page(page_number)
    return render(request, 'news.html', {'articles': articles})

def index(request):
    news_articles = Article.objects.filter(
        category__slug="tin-tuc-su-kien",
        approved=True
    ).order_by('-created_at')[:2]  # chỉ lấy 2 bài mới nhất

    paginator = Paginator(news_articles, 5)
    page_number = request.GET.get('page')
    articles = paginator.get_page(page_number)
    return render(request, 'index.html', {'articles': articles})

def knowledge(request):
    news_articles = Article.objects.filter(
        category__slug="kien-thuc-ve-bong-ro",
        approved=True
    ).order_by('-created_at')

    paginator = Paginator(news_articles, 5)
    page_number = request.GET.get('page')
    articles = paginator.get_page(page_number)
    return render(request, 'knowledge.html', {'articles': articles})

def single_blog(request):
    return render(request, "single_blog.html")

from django.shortcuts import get_object_or_404

def search_results(request):
    query = request.GET.get('q', '').strip()
    articles = Article.objects.all().order_by('-created_at')
    if query and len(query) >= 2:
        articles = articles.filter(Q(title__icontains=query) | Q(content__icontains=query))

    paginator = Paginator(articles, 5)
    page_number = request.GET.get('page')
    articles_page = paginator.get_page(page_number)

    # Lấy user từ session
    session_user = None
    session_user_id = request.session.get("user_id")
    if session_user_id:
        session_user = get_object_or_404(CustomUser, id=session_user_id)

    return render(request, 'search_results.html', {
        'articles': articles_page,
        'query': query,
        'session_user': session_user
    })

# ------------------ ADMIN DASHBOARD ------------------
@login_required
@role_required("admin")
def admin_dashboard(request):
    articles = Article.objects.all().order_by("-created_at")
    return render(request, "admin_dashboard.html", {"articles": articles})

class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ["title", "content", "category"]

@login_required
@role_required("admin")
def edit_user_role(request, user_id):
    user = get_object_or_404(CustomUser, id=user_id)
    if request.method == "POST":
        new_role = request.POST.get("role")
        user.role = new_role
        user.save()
        messages.success(request, f"Đã cập nhật role cho {user.username}")
        return redirect("user_management")
    return render(request, "admin/edit_user_role.html", {"user": user})

#phê duyêtj
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
@role_required("admin")
def approve_article_ajax(request, article_id):
    if request.method == "POST":
        article = get_object_or_404(Article, id=article_id)
        article.approved = True
        article.save()
        return JsonResponse({"success": True})
    return JsonResponse({"success": False})

# ------------------ OTHER DASHBOARDS ------------------
@login_required
def dashboard(request):
    user = request.user
    if user.role == "admin":
        articles = Article.objects.all().order_by("-created_at")
        return render(request, "admin_dashboard.html", {"articles": articles})
    elif user.role == "poster":
        articles = Article.objects.filter(user=user).order_by("-created_at")
        return render(request, "poster_dashboard.html", {"articles": articles})
    elif user.role == "comment_mod":
        comments = Comment.objects.all().order_by("-created_at")
        return render(request, "comment_dashboard.html", {"comments": comments})
    else:
        return redirect("index")


# ------------------ COMMENTS ------------------
from django.contrib.auth import get_user_model

User = get_user_model()
from django.shortcuts import get_object_or_404
from django.http import JsonResponse


# ------------------ COMMENTS ------------------
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from .models import Article, Comment, CustomUser
MAX_COMMENT_LENGTH = 200

def add_comment(request, article_id):
    print("Request method:", request.method)
    if request.method != "POST":
        print("Invalid method")
        return JsonResponse({"error": "Invalid method"})
    content = request.POST.get("content", "").strip()
    if len(content) > MAX_COMMENT_LENGTH:
        return JsonResponse({"error": f"Nội dung không được quá {MAX_COMMENT_LENGTH} ký tự"})
    session_user_id = request.session.get("user_id")
    print("Session user_id:", session_user_id)
    if not session_user_id:
        print("User not logged in")
        return JsonResponse({'error': 'User chưa login hoặc session hết hạn'}, status=403)

    try:
        user_instance = CustomUser.objects.get(id=session_user_id)
        print("User instance:", user_instance)
    except CustomUser.DoesNotExist:
        print("User not found in DB")
        return JsonResponse({'error': 'User không tồn tại'}, status=404)

    content = request.POST.get("content", "").strip()
    print("Comment content:", content)
    if not content:
        print("Empty content")
        return JsonResponse({"error": "Nội dung không được để trống"})

    article = get_object_or_404(Article, id=article_id)
    comment = Comment.objects.create(
        article=article,
        user=user_instance,
        content=content
    )
    print("Comment created:", comment)

    return JsonResponse({
        "id": comment.id,
        "user": user_instance.username,
        "content": comment.content,
        "created_at": comment.created_at.strftime("%Y-%m-%d %H:%M")
    })

def reply_comment(request, comment_id):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid method"}, status=405)

    user_id = request.session.get("user_id")
    if not user_id:
        return JsonResponse({"error": "Chưa login"}, status=403)

    user = CustomUser.objects.get(id=user_id)
    parent_comment = get_object_or_404(Comment, id=comment_id)
    content = request.POST.get("content", "").strip()
    if not content:
        return JsonResponse({"error": "Nội dung trống"})

    reply = Comment.objects.create(
        article=parent_comment.article,
        user=user,
        content=content,
        parent=parent_comment
    )

    return JsonResponse({
        "id": reply.id,
        "user": user.username,
        "content": reply.content,
        "created_at": reply.created_at.strftime("%Y-%m-%d %H:%M")
    })


def toggle_like(request, comment_id):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid method"})

    session_user_id = request.session.get("user_id")
    if not session_user_id:
        return JsonResponse({"error": "Chưa đăng nhập"}, status=403)

    # Thay User bằng CustomUser
    from .models import CustomUser

    user_instance = get_object_or_404(CustomUser, id=session_user_id)

    comment = get_object_or_404(Comment, id=comment_id)
    like, created = CommentLike.objects.get_or_create(comment=comment, user=user_instance)
    if not created:
        like.delete()

    return JsonResponse({"likes_count": comment.likes.count()})


from .models import Comment, CustomUser, Report
from django.shortcuts import get_object_or_404
from django.http import JsonResponse

def report_comment(request, comment_id):
    if request.method != "POST":
        return JsonResponse({"error": "Invalid method"})

    session_user_id = request.session.get("user_id")
    if not session_user_id:
        return JsonResponse({"error": "Chưa đăng nhập"}, status=403)

    # Sử dụng CustomUser
    user_instance = get_object_or_404(CustomUser, id=session_user_id)

    comment = get_object_or_404(Comment, id=comment_id)
    reason = request.POST.get("reason", "")
    Report.objects.create(comment=comment, user=user_instance, reason=reason)

    return JsonResponse({"status": "ok", "message": "Đã báo cáo"})
#REPORT_LIST
from django.shortcuts import render
from .models import Report

def report_list(request):
    reports = Report.objects.all().select_related('comment', 'user').order_by("-created_at")
    return render(request, 'comment_dashboard.html', {'reports': reports})
#REPORT XỬ LÍ
from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from .models import Report, Comment, CustomUser

@login_required
@role_required("admin")
def resolve_comment(request, report_id, action):
    if request.method == "POST":
        report = get_object_or_404(Report, id=report_id)
        report.is_resolved = True
        report.save()

        user = report.comment.user  # lấy người comment
        if action == "delete":
            report.comment.delete()

            # Đếm số comment đã bị xóa của user (ví dụ dựa trên Report đã resolve)
            deleted_reports_count = Report.objects.filter(
                comment__user=user,
                is_resolved=True,
                comment__isnull=True  # comment đã bị xóa
            ).count()

            if deleted_reports_count >= 3 and user.status != "inactive":
                user.status = "inactive"
                user.save()
                # Bạn có thể thêm thông báo: messages.success(request, f"User {user.username} bị khóa do 3 comment bị xóa")

        return JsonResponse({"status": "ok", "action": action})

    return JsonResponse({"error": "Invalid method"}, status=405)

#CHÚ Ý CHỖ NÀY CHỈNH QUYỀN - CHỖ NI CHỈNH LẠI AUTHOR
@login_required
@role_required("poster", "admin")
def poster_dashboard(request):
    user = request.user
    if user.role == "admin":
        # admin xem tất cả bài viết
        articles = Article.objects.all().order_by("-created_at")
    else:
        # poster xem bài của chính mình
        articles = Article.objects.filter(user=user).order_by("-created_at")

    return render(request, "poster_dashboard.html", {"articles": articles})

#List comment cho cả Pagination
from django.core.paginator import Paginator


@login_required
@role_required("comment_mod", "admin")
def comment_dashboard(request):
    comments_list = Comment.objects.all().order_by("-created_at")
    paginator = Paginator(comments_list, 7)  # 7 comment/trang
    page_number = request.GET.get("page")
    comments = paginator.get_page(page_number)

    return render(request, "comment_dashboard.html", {"reports": comments})

#API
from rest_framework import serializers, viewsets, permissions
from .models import Article, Comment, CommentLike, Report

# ------------------ Serializers ------------------
class CommentSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField()
    class Meta:
        model = Comment
        fields = ['id', 'user', 'content', 'created_at', 'parent']

class ArticleSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField()
    comments = CommentSerializer(many=True, read_only=True)
    class Meta:
        model = Article
        fields = ['id', 'title', 'slug', 'content', 'user', 'category', 'created_at', 'comments']

# ------------------ ViewSets ------------------
class ArticleViewSet(viewsets.ModelViewSet):
    queryset = Article.objects.all().order_by('-created_at')
    serializer_class = ArticleSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all().order_by('-created_at')
    serializer_class = CommentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
#Article by Categories
from rest_framework import generics
from .models import Article
from .serializers import ArticleSerializer

class ArticleListByCategory(generics.ListAPIView):
    serializer_class = ArticleSerializer

    def get_queryset(self):
        category_slug = self.kwargs.get("category_slug")
        return Article.objects.filter(category__slug=category_slug).order_by("-created_at")

#login views
from django.contrib.auth.views import LoginView
from django.urls import reverse_lazy

class CustomLoginView(LoginView):
    template_name = "login.html"

    def get_success_url(self):
        return login_redirect_by_role(self.request.user)
# Thêm bài viết
@login_required
@role_required("poster", "admin")
def add_article(request):
    form = ArticleForm(request.POST or None, request.FILES or None)

    if request.method == "POST" and form.is_valid():
        article = form.save(commit=False)
        article.user = request.user  # gán tác giả

        # Lấy file từ request.FILES
        banner_file = request.FILES.get("image")
        if banner_file:
            article.image = banner_file  # gán ảnh trước khi save

        article.save()  # <-- save LÚC NÀY sẽ lưu cả ảnh

        messages.success(request, "Thêm bài viết thành công")
        return redirect("poster_dashboard")

    categories = Category.objects.all()
    return render(request, "add_article.html", {
        "form": form,
        "categories": categories
    })

#Xóa bài viết
from django.shortcuts import get_object_or_404, redirect

def delete_article(request, id):
    if request.method == "POST":
        article = get_object_or_404(Article, id=id)  # <- nếu không có thì báo 404
        article.delete()
        return redirect('/dashboard/posts/')  # đổi thành trang danh sách bài viết
    else:
        return redirect('/dashboard/posts/')
#Chỉnh sửa bài viết
@login_required
@role_required("poster", "admin")
def edit_article(request, article_id):
    article = get_object_or_404(Article, id=article_id)

    # Nếu user là poster, chỉ cho sửa bài của chính họ
    if request.user.role == "poster" and article.user != request.user:
        messages.error(request, "Bạn không có quyền chỉnh sửa bài viết này")
        return redirect("poster_dashboard")

    form = ArticleForm(request.POST or None, request.FILES or None, instance=article)

    # **Thêm phần ghi chú**
    note, created = Note.objects.get_or_create(
        article=article, defaults={'title': '', 'content': ''}
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Cập nhật bài viết thành công!")
        return redirect("poster_dashboard")

    categories = Category.objects.all()
    return render(request, "edit_article.html", {
        "form": form,
        "article": article,
        "categories": categories,
        "note": note,  # truyền note vào template
    })

#NOTE BÀI VIẾT
from django.shortcuts import render, redirect, get_object_or_404
from .models import Note, Article
from .forms import NoteForm

def note_view(request, article_id):
    article = get_object_or_404(Article, pk=article_id)
    note, created = Note.objects.get_or_create(article=article, defaults={'title': '', 'content': ''})

    if request.method == 'POST':
        form = NoteForm(request.POST, instance=note)
        if form.is_valid():
            form.save()
            # Chỉ sửa redirect thành poster_dashboard
            return redirect('poster_dashboard')  # <-- Tên URL dashboard của bạn
    else:
        form = NoteForm(instance=note)

    return render(request, 'note.html', {'form': form, 'note': note})
#XEM DEMO
from django.shortcuts import render, get_object_or_404
from .models import Article

def view_article(request, article_id):
    article = get_object_or_404(Article, pk=article_id)
    return render(request, 'view_article.html', {'article': article})
#TRẠNG THÁI BÀI VIẾT
# Cập nhật trạng thái bài viết
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
from .models import Article

@require_POST
@csrf_exempt
def update_status(request, article_id):
    article = get_object_or_404(Article, pk=article_id)
    new_status = request.POST.get("status")

    # Không gửi status → báo lỗi
    if not new_status:
        return JsonResponse({"success": False, "error": "Thiếu trạng thái"})

    # Gán và lưu
    article.status = new_status
    article.save()

    return JsonResponse({"success": True, "status": new_status})
