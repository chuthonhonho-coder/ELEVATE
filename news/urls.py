from django.urls import path, reverse_lazy
from django.contrib.auth import views as auth_views
from django.conf import settings
from django.conf.urls.static import static
from . import views
from .forms import CustomAuthForm
from .views import CustomLoginView

from .views import profile_view, toggle_save_article

urlpatterns = [
    # Trang chủ + bài viết
    path("", views.index, name="index"),
    path("about/", views.about_view, name="about"),
    path("article/<slug:slug>/", views.article_detail, name="article_detail"),
    path("popup-fragment/", views.popup_fragment, name="popup-fragment"),
    path("news/", views.news_list, name="news"),
    path("index/", views.index, name="index"), #Trang chủ
    path("knowledge/", views.knowledge, name="knowledge"),
    path("single_blog/", views.single_blog, name="single_blog"),

    #TRẠNG THÁI BÀI VIẾT
    path('article/update-status/<int:article_id>/', views.update_status, name='update_status'),
    #Đổi mật khẩu

    #Xóa bài
    path('delete_article/<int:id>/', views.delete_article, name='delete_article'),
    #Chỉnh sửa bai viết
    path('article/edit/<int:article_id>/', views.edit_article, name='edit_article'),
    # Tìm kiếm
    path("search/", views.search_results, name="search_results"),

    # Auth
    path("register/", views.register, name="register"),
    path("login/", views.login_view, name="login"),  # dùng view tự build-CHÚ Ý VÒNG LẶP
    path("logout/", views.logout_view, name="logout"),  # dùng view tự build
    #Quên mật khẩu
    path("forgot-password/", views.forgot_password, name="forgot_password"),

    # Dashboard (phân quyền tự động)
    path('logout/', views.logout_view, name='logout'),
    path("dashboard/", views.user_management, name="admin_dashboard"),
    path("add_article/", views.add_article, name="add_article"), #Tức là route trùng name?
    path("edit_article/", views.edit_article, name="edit_article"),  # Tức là route trùng name?
    path("dashboard/users/<int:user_id>/edit/", views.edit_user_role, name="edit_user_role"),
    path("dashboard/posts/", views.poster_dashboard, name="poster_dashboard"),
    #REPORT
    path('dashboard/comments/', views.report_list, name='comment_dashboard'),
    #Xử lí Report
    path('dashboard/comments/<int:report_id>/<str:action>/', views.resolve_comment, name='resolve_comment'),


    path('approve_article/<int:article_id>/', views.approve_article_ajax, name='approve_article'),
    path('add_user/', views.add_user, name='add_user'), #TẠO USERS TỪ TRANG QUẢN TRỊ
    # Xóa user
    path('dashboard/users/<int:user_id>/delete/', views.delete_user, name='delete_user'),
    # Tạm khóa user
    path('dashboard/users/<int:user_id>/toggle_status/', views.toggle_user_status, name='toggle_user_status'),

    #NOTE BÀI
    path('note/<int:article_id>/', views.note_view, name='note_view'),
    path('view_article/<int:article_id>/', views.view_article, name='view_article'), #XEM DEMO

    # AJAX cho comment
    path("comment/add/<int:article_id>/", views.add_comment, name="add_comment"),
    path("comment/reply/<int:comment_id>/", views.reply_comment, name="reply_comment"),
    path("comment/like/<int:comment_id>/", views.toggle_like, name="toggle_like"),
    path("comment/report/<int:comment_id>/", views.report_comment, name="report_comment"),
   #BÀI ĐÃ XEM/ LƯU CỦA USER
    path("profile/change-password/", views.change_password, name="change_password"),
    path("profile/<int:user_id>/",profile_view, name="profile"),
   path("article/<int:article_id>/save-toggle/", toggle_save_article, name="toggle_save_article"),

    # API
    path("api/articles/<str:category_slug>/", views.ArticleListByCategory.as_view(), name="api_articles_by_category"),
]

# Phục vụ media files khi DEBUG=True
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
