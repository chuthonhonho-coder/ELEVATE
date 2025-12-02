from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("", include("news.urls")),         # web
    path("api/", include("news.api_urls")), # API
    path('ckeditor/', include('ckeditor_uploader.urls')), #chèn hình ảnh vào bài viết
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
