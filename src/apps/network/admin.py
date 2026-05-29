from django.contrib import admin
from django.utils.translation import gettext_lazy as _

from apps.network.models import Comment, Follow, Like, Post


class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0
    fields = ("content", "parent", "created_at")
    readonly_fields = ("created_at",)
    show_change_link = True


class LikeInline(admin.TabularInline):
    model = Like
    extra = 0
    fields = ("user", "created_at")
    readonly_fields = ("created_at",)


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = ("user", "short_content", "comment_count", "like_count", "created_at")
    list_filter = ("created_at",)
    search_fields = ("user__username", "user__email", "content")
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by")
    date_hierarchy = "created_at"
    inlines = [CommentInline, LikeInline]

    fieldsets = (
        (None, {"fields": ("user", "content", "media")}),
        (_("Metadados"), {"fields": ("created_at", "updated_at", "created_by", "updated_by"), "classes": ("collapse",)}),
    )

    @admin.display(description=_("Conteúdo"))
    def short_content(self, obj):
        return obj.content[:80] + "…" if len(obj.content) > 80 else obj.content

    @admin.display(description=_("Comentários"))
    def comment_count(self, obj):
        return obj.comments.count()

    @admin.display(description=_("Curtidas"))
    def like_count(self, obj):
        return obj.likes.count()


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("post", "short_content", "parent", "created_at")
    list_filter = ("created_at",)
    search_fields = ("content", "post__content")
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by")
    raw_id_fields = ("post", "parent")

    @admin.display(description=_("Conteúdo"))
    def short_content(self, obj):
        return obj.content[:80] + "…" if len(obj.content) > 80 else obj.content


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ("user", "post", "comment", "created_at")
    list_filter = ("created_at",)
    search_fields = ("user__username", "user__email")
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by")
    raw_id_fields = ("post", "comment")


@admin.register(Follow)
class FollowAdmin(admin.ModelAdmin):
    list_display = ("follower", "followed", "created_at")
    list_filter = ("created_at",)
    search_fields = ("follower__username", "follower__email", "followed__username", "followed__email")
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by")
    raw_id_fields = ("follower", "followed")
