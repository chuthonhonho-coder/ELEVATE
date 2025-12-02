from django.urls import path
from . import views

urlpatterns = [
    # Comment API
    path("article/<int:article_id>/comment/", views.add_comment, name="add_comment"),
    path("comment/<int:comment_id>/reply/", views.reply_comment, name="reply_comment"),
    path("comment/<int:comment_id>/like/", views.toggle_like, name="toggle_like"),
    path("comment/<int:comment_id>/report/", views.report_comment, name="report_comment"),

    # Articles theo category
    path("articles/<slug:category_slug>/", views.ArticleListByCategory.as_view(), name="article-list-by-category"),
]
