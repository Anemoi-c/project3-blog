"""Views for the public blog and the owner-only editor."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BlogPostForm, StyledAuthenticationForm
from .models import BlogPost


class NotebookLoginView(LoginView):
    """Sign-in page that remembers where the visitor wanted to go."""

    template_name = "registration/login.html"
    authentication_form = StyledAuthenticationForm
    redirect_authenticated_user = True


def home(request):
    """Public homepage: author introduction and every post, newest first."""
    posts = list(BlogPost.objects.select_related("owner").all())
    context = {
        "posts": posts,
        "featured": posts[0] if posts else None,
        "rest": posts[1:],
        "post_count": len(posts),
    }
    return render(request, "blogs/home.html", context)


def post_detail(request, pk):
    """Public full-text view of one post."""
    post = get_object_or_404(BlogPost.objects.select_related("owner"), pk=pk)
    more_posts = list(BlogPost.objects.select_related("owner").exclude(pk=post.pk)[:3])
    can_edit = request.user.is_authenticated and post.owner_id == request.user.pk
    return render(
        request,
        "blogs/post_detail.html",
        {"post": post, "more_posts": more_posts, "can_edit": can_edit},
    )


@login_required
def post_create(request):
    """New post: the signed-in user becomes the owner of the new record."""
    if request.method == "POST":
        form = BlogPostForm(request.POST)
        if form.is_valid():
            post = form.save(commit=False)
            post.owner = request.user
            post.save()
            messages.success(request, "发布成功！文章已出现在首页，所有访客都能阅读。")
            return redirect(post)
    else:
        form = BlogPostForm()
    return render(request, "blogs/post_form.html", {"form": form, "mode": "create", "post": None})


def _refuse_change(request, post, action):
    """Render a 403 page; called before any form is bound or saved."""
    attempted_title = request.POST.get("title", "").strip() if request.method == "POST" else ""
    action_zh = {"edit": "编辑", "delete": "删除"}.get(action, "修改")
    return render(
        request,
        "blogs/403.html",
        {
            "post": post,
            "post_owner": post.owner_name,
            "attempted_title": attempted_title,
            "action": action,
            "action_zh": action_zh,
        },
        status=403,
    )


@login_required
def post_edit(request, pk):
    """Edit post: only the owner may load the form or submit changes."""
    post = get_object_or_404(BlogPost.objects.select_related("owner"), pk=pk)

    # Ownership is checked before the form is created, so another account can
    # neither see the edit form nor change the record with a crafted POST.
    if post.owner_id != request.user.pk:
        return _refuse_change(request, post, "edit")

    if request.method == "POST":
        form = BlogPostForm(request.POST, instance=post)
        if form.is_valid():
            updated = form.save()
            messages.success(request, "修改已保存。访客看到的已经是更新后的版本。")
            return redirect(updated)
    else:
        form = BlogPostForm(instance=post)
    return render(request, "blogs/post_form.html", {"form": form, "mode": "edit", "post": post})


@login_required
def post_delete(request, pk):
    """Delete post: owner only, confirmed with a POST request."""
    post = get_object_or_404(BlogPost.objects.select_related("owner"), pk=pk)

    if post.owner_id != request.user.pk:
        return _refuse_change(request, post, "delete")

    if request.method == "POST":
        title = post.title
        post.delete()
        messages.success(request, f"《{title}》已删除。")
        return redirect("blogs:home")
    return render(request, "blogs/post_confirm_delete.html", {"post": post})


def permission_denied(request, exception=None):
    """Fallback 403 handler for requests outside the editor views."""
    return render(
        request,
        "blogs/403.html",
        {
            "post": None,
            "post_owner": None,
            "attempted_title": "",
            "action": "access",
            "action_zh": "修改",
        },
        status=403,
    )


def page_not_found(request, exception=None):
    """Fallback 404 handler."""
    return render(request, "blogs/404.html", status=404)
