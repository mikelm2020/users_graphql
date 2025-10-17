from django.contrib import admin

from users.models import Profile, User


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
