from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Count, Exists, OuterRef
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import CommentForm, PostForm, ProfileForm, RegisterForm
from .models import Comment, Follow, Like, Post


def annotated_posts(qs, user):
    """Adds like_count, comment_count and `liked` (by the current user) to each post."""
    return qs.select_related("author", "author__profile").annotate(
        like_count=Count("likes", distinct=True),
        comment_count=Count("comments", distinct=True),
        liked=Exists(Like.objects.filter(post=OuterRef("pk"), user=user)),
    ).order_by("-created_at", "-pk")


def paginate(request, qs, per_page=15):
    return Paginator(qs, per_page).get_page(request.GET.get("page"))


def followed_ids(user):
    return set(user.following_set.values_list("following_id", flat=True))


# ---------- auth ----------

def register(request):
    if request.user.is_authenticated:
        return redirect("feed")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome to Hubbub! Add a short bio so people know who you are.")
        return redirect("edit_profile")
    return render(request, "registration/register.html", {"form": form})


# ---------- feed & posts ----------

@login_required
def feed(request):
    scope = request.GET.get("scope", "following")
    posts = annotated_posts(Post.objects.all(), request.user)
    if scope != "everyone":
        scope = "following"
        ids = followed_ids(request.user) | {request.user.id}
        posts = posts.filter(author_id__in=ids)
    return render(request, "core/feed.html", {
        "page": paginate(request, posts), "form": PostForm(), "scope": scope,
    })


@login_required
@require_POST
def create_post(request):
    form = PostForm(request.POST)
    if form.is_valid():
        post = form.save(commit=False)
        post.author = request.user
        post.save()
        messages.success(request, "Posted.")
    else:
        messages.error(request, "Write something (up to 280 characters) before posting.")
    return redirect(request.POST.get("next") or "feed")


@login_required
def post_detail(request, pk):
    post = get_object_or_404(annotated_posts(Post.objects.all(), request.user), pk=pk)
    comments = post.comments.select_related("author", "author__profile")
    return render(request, "core/post_detail.html", {
        "post": post, "comments": comments, "form": CommentForm(),
    })


@login_required
@require_POST
def delete_post(request, pk):
    post = get_object_or_404(Post, pk=pk, author=request.user)
    post.delete()
    messages.success(request, "Post deleted.")
    return redirect("profile", username=request.user.username)


@login_required
@require_POST
def toggle_like(request, pk):
    post = get_object_or_404(Post, pk=pk)
    like, created = Like.objects.get_or_create(user=request.user, post=post)
    if not created:
        like.delete()
    return JsonResponse({"liked": created, "count": post.likes.count()})


@login_required
@require_POST
def add_comment(request, pk):
    post = get_object_or_404(Post, pk=pk)
    form = CommentForm(request.POST)
    if form.is_valid():
        c = form.save(commit=False)
        c.post, c.author = post, request.user
        c.save()
    else:
        messages.error(request, "Replies can't be empty or longer than 280 characters.")
    return redirect("post_detail", pk=pk)


@login_required
@require_POST
def delete_comment(request, pk):
    comment = get_object_or_404(Comment, pk=pk, author=request.user)
    post_id = comment.post_id
    comment.delete()
    return redirect("post_detail", pk=post_id)


# ---------- profiles & follows ----------

@login_required
def profile(request, username):
    user = get_object_or_404(User.objects.select_related("profile"), username=username)
    posts = annotated_posts(user.posts.all(), request.user)
    return render(request, "core/profile.html", {
        "profile_user": user,
        "page": paginate(request, posts),
        "followers": user.follower_set.count(),
        "following": user.following_set.count(),
        "post_total": user.posts.count(),
        "is_following": Follow.objects.filter(follower=request.user, following=user).exists(),
    })


@login_required
def edit_profile(request):
    form = ProfileForm(request.POST or None, instance=request.user.profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile saved.")
        return redirect("profile", username=request.user.username)
    return render(request, "core/edit_profile.html", {"form": form})


@login_required
@require_POST
def toggle_follow(request, username):
    target = get_object_or_404(User, username=username)
    if target == request.user:
        return JsonResponse({"error": "You can't follow yourself."}, status=400)
    rel, created = Follow.objects.get_or_create(follower=request.user, following=target)
    if not created:
        rel.delete()
    return JsonResponse({"following": created, "followers": target.follower_set.count()})


@login_required
def people(request):
    q = request.GET.get("q", "").strip()
    users = User.objects.select_related("profile").exclude(pk=request.user.pk)
    if q:
        users = users.filter(username__icontains=q)
    users = users.annotate(follower_total=Count("follower_set", distinct=True)).order_by("-follower_total", "username")
    return render(request, "core/people.html", {
        "page": paginate(request, users, 20), "q": q, "followed": followed_ids(request.user),
    })
