from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST, require_safe

from .forms import CommentForm, PostForm, ProfileForm
from .models import Category, Comment, Post

POSTS_PER_PAGE = 10


def publication_conditions():
    return Q(
        is_published=True,
        pub_date__lte=timezone.now(),
        category__is_published=True,
    )


def posts_with_related():
    return Post.objects.select_related('author', 'category', 'location')


def visible_posts(user):
    conditions = publication_conditions()
    if user.is_authenticated:
        conditions |= Q(author=user)
    return posts_with_related().filter(conditions)


def paginate(request, posts):
    posts = posts.annotate(comment_count=Count('comments')).order_by(
        '-pub_date', '-pk',
    )
    return Paginator(posts, POSTS_PER_PAGE).get_page(request.GET.get('page'))


@require_safe
def index(request):
    posts = posts_with_related().filter(publication_conditions())
    return render(
        request, 'blog/index.html', {'page_obj': paginate(request, posts)},
    )


@require_safe
def post_detail(request, pk):
    post = get_object_or_404(visible_posts(request.user), pk=pk)
    return render(
        request,
        'blog/detail.html',
        {
            'post': post,
            'comments': post.comments.select_related('author'),
            'form': CommentForm(),
        },
    )


@require_safe
def category_posts(request, category_slug):
    category = get_object_or_404(
        Category, slug=category_slug, is_published=True,
    )
    posts = posts_with_related().filter(
        publication_conditions(), category=category,
    )
    return render(
        request, 'blog/category.html',
        {'category': category, 'page_obj': paginate(request, posts)},
    )


@require_safe
def profile(request, username):
    owner = get_object_or_404(get_user_model(), username=username)
    posts = visible_posts(request.user).filter(author=owner)
    return render(
        request, 'blog/profile.html',
        {'profile': owner, 'page_obj': paginate(request, posts)},
    )


@login_required
def edit_profile(request):
    data = request.POST if request.method == 'POST' else None
    form = ProfileForm(data, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        return redirect('blog:profile', username=user.username)
    return render(request, 'blog/user.html', {'form': form})


@login_required
def create_post(request):
    form = PostForm()
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.save()
            return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def edit_post(request, pk):
    post = get_object_or_404(posts_with_related(), pk=pk)
    if post.author_id != request.user.pk:
        return redirect('blog:post_detail', pk=pk)
    form = PostForm(instance=post)
    if request.method == 'POST':
        form = PostForm(request.POST, request.FILES, instance=post)
        if form.is_valid():
            form.save()
            return redirect('blog:post_detail', pk=pk)
    return render(request, 'blog/create.html', {'form': form})


@login_required
def delete_post(request, pk):
    post = get_object_or_404(posts_with_related(), pk=pk)
    if (
        post.author_id != request.user.pk
        and not request.user.has_perm('blog.delete_post')
    ):
        return redirect('blog:post_detail', pk=pk)
    if request.method == 'POST':
        post.delete()
        return redirect('blog:index')
    return render(
        request, 'blog/create.html', {'form': PostForm(instance=post)},
    )


@login_required
@require_POST
def add_comment(request, pk):
    post = get_object_or_404(visible_posts(request.user), pk=pk)
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.post = post
        comment.author = request.user
        comment.save()
        return redirect('blog:post_detail', pk=pk)
    return render(request, 'blog/detail.html', {
        'post': post, 'comments': post.comments.select_related('author'),
        'form': form,
    })


@login_required
def edit_comment(request, pk, comment_id):
    post = get_object_or_404(visible_posts(request.user), pk=pk)
    comment = get_object_or_404(Comment, pk=comment_id, post=post)
    if comment.author_id != request.user.pk:
        return redirect('blog:post_detail', pk=pk)
    data = request.POST if request.method == 'POST' else None
    form = CommentForm(data, instance=comment)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('blog:post_detail', pk=pk)
    return render(
        request, 'blog/comment.html', {'comment': comment, 'form': form},
    )


@login_required
def delete_comment(request, pk, comment_id):
    post = get_object_or_404(visible_posts(request.user), pk=pk)
    comment = get_object_or_404(Comment, pk=comment_id, post=post)
    if (
        comment.author_id != request.user.pk
        and not request.user.has_perm('blog.delete_comment')
    ):
        return redirect('blog:post_detail', pk=pk)
    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', pk=pk)
    return render(request, 'blog/comment.html', {'comment': comment})
