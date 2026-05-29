from datetime import datetime, timezone as tz
from urllib.parse import quote_plus, unquote_plus

from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.shortcuts import redirect, render
from django.views.generic import TemplateView

from apps.network.forms.create_post import CreatePostForm
from apps.network.models import Post

PAGE_SIZE = 15


class HomeView(LoginRequiredMixin, TemplateView):
    template_name = 'network/home.html'

    def _base_queryset(self):
        user = self.request.user
        return (
            Post.objects
            .filter(Q(user=user) | Q(user__followers__follower=user))
            .select_related("user", "user__profile")
            .distinct()
            .order_by("-created_at")
        )

    def _get_page(self, cursor=None):
        queryset = self._base_queryset()

        if cursor:
            try:
                dt = datetime.fromisoformat(unquote_plus(cursor))
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=tz.utc)
                queryset = queryset.filter(created_at__lt=dt)
            except (ValueError, TypeError):
                pass

        posts = list(queryset[:PAGE_SIZE + 1])
        has_next = len(posts) > PAGE_SIZE
        posts = posts[:PAGE_SIZE]

        next_cursor = None
        if has_next and posts:
            next_cursor = quote_plus(posts[-1].created_at.isoformat())

        return posts, next_cursor

    def get(self, request, *args, **kwargs):
        cursor = request.GET.get("cursor")
        posts, next_cursor = self._get_page(cursor)

        if cursor and request.headers.get("HX-Request"):
            return render(request, "network/partials/posts_list.html", {
                "posts": posts,
                "next_cursor": next_cursor,
            })

        self._posts = posts
        self._next_cursor = next_cursor
        return super().get(request, *args, **kwargs)

    def post(self, request, **kwargs):
        form = CreatePostForm(request.POST, request.FILES)

        if form.is_valid():
            post = form.save(commit=False)
            post.user = request.user
            post.save()
            return redirect('network:home')

        context = self.get_context_data(create_post=form)
        return self.render_to_response(context)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["posts"] = getattr(self, "_posts", [])
        context["next_cursor"] = getattr(self, "_next_cursor", None)
        context.setdefault("create_post", CreatePostForm())
        return context
