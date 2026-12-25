"""Project-level URL configuration for Blog."""

from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

from blogs.views import NotebookLoginView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/login/", NotebookLoginView.as_view(), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("", include("blogs.urls")),
]

handler403 = "blogs.views.permission_denied"
handler404 = "blogs.views.page_not_found"
