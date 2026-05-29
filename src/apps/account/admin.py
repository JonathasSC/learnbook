from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.core.exceptions import PermissionDenied
from django.utils.translation import gettext_lazy as _

from apps.account.models import User, UserDeletionSchedule, UserProfile


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    fk_name = "user"
    can_delete = False
    verbose_name_plural = _("Perfil")
    fields = ("avatar", "bio", "location", "birth_date", "is_verified", "is_teacher")


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    inlines = [UserProfileInline]

    fieldsets = (
        (None, {"fields": ("username", "email", "password")}),
        (_("Informações Pessoais"), {"fields": ("first_name", "last_name")}),
        (_("Permissões"), {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        (_("Datas Importantes"), {"fields": ("last_login", "date_joined")}),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("username", "email", "password1", "password2"),
        }),
    )

    list_display = ("email", "username", "full_name", "is_active", "is_staff", "is_verified", "date_joined")
    list_filter = ("is_active", "is_staff", "is_superuser", "profile__is_verified", "profile__is_teacher")
    search_fields = ("email", "username", "first_name", "last_name")
    readonly_fields = ("last_login", "date_joined")
    ordering = ("-date_joined",)
    date_hierarchy = "date_joined"

    actions = ["close_account", "reactivate_account"]

    @admin.display(description=_("Nome completo"))
    def full_name(self, obj):
        return obj.get_full_name() or "—"

    @admin.display(description=_("Verificado"), boolean=True)
    def is_verified(self, obj):
        return getattr(getattr(obj, "profile", None), "is_verified", False)

    @admin.action(description=_("Encerrar contas selecionadas"))
    def close_account(self, request, queryset):
        updated = queryset.filter(is_active=True).update(is_active=False)
        self.message_user(request, _(f"{updated} conta(s) encerrada(s) com sucesso."))

    @admin.action(description=_("Reativar contas selecionadas"))
    def reactivate_account(self, request, queryset):
        updated = queryset.filter(is_active=False).update(is_active=True)
        self.message_user(request, _(f"{updated} conta(s) reativada(s) com sucesso."))

    def has_delete_permission(self, request, obj=None):
        return request.user.is_superuser

    def delete_model(self, request, obj):
        if not request.user.is_superuser:
            raise PermissionDenied(_("Você não tem permissão para excluir usuários."))
        super().delete_model(request, obj)

    def delete_queryset(self, request, queryset):
        if not request.user.is_superuser:
            raise PermissionDenied(_("Você não tem permissão para excluir usuários."))
        super().delete_queryset(request, queryset)


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "location", "is_verified", "is_teacher", "created_at")
    list_filter = ("is_verified", "is_teacher")
    search_fields = ("user__username", "user__email", "location", "bio")
    readonly_fields = ("created_at", "updated_at")
    raw_id_fields = ("user",)


@admin.register(UserDeletionSchedule)
class UserDeletionScheduleAdmin(admin.ModelAdmin):
    list_display = ("user", "requested_at", "scheduled_for", "cancelled_at", "is_active")
    list_filter = ("scheduled_for", "cancelled_at")
    search_fields = ("user__username", "user__email", "reason")
    readonly_fields = ("requested_at",)

    @admin.display(description=_("Ativa"), boolean=True)
    def is_active(self, obj):
        return obj.cancelled_at is None
