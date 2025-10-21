from django.contrib import admin

from users.models import Mayorista, Profile, Provider, User, UserAssociation


# Register your models here.
@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    """Admin View for User"""

    list_display = (
        "id",
        "username",
        "email",
        "name",
        "paternal_sure_name",
        "maternal_sure_name",
    )
    list_filter = ("id", "created_at")


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    """Admin View for Profile"""

    list_display = ("user_id", "ocupation")
    ordering = ("user_id",)


@admin.register(UserAssociation)
class UserAssociationAdmin(admin.ModelAdmin):
    """Admin View for UserAssociation"""

    list_display = ("id", "provider_id", "mayorista_id", "user_id")


@admin.register(Mayorista)
class MayoristaAdmin(admin.ModelAdmin):
    """Admin View for Mayorista"""

    list_display = ("id", "name")
    ordering = ("name",)


@admin.register(Provider)
class ProviderAdmin(admin.ModelAdmin):
    """Admin View for Provider"""

    list_display = ("id", "name", "company_name", "company_email")
    ordering = ("name",)
