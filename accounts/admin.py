
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Project, Blog, Media, Volunteer, ContactMessage, Donation 


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    model = User

    list_display = (
        "email",
        "full_name",
        "role",
        "status",
        "is_active",
        "is_staff",
    )

    ordering = ("email",)

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Personal Information", {
            "fields": ("full_name", "role", "status")
        }),
        ("Permissions", {
            "fields": (
                "is_active",
                "is_staff",
                "is_superuser",
                "groups",
                "user_permissions",
            )
        }),
    )

    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": (
                "email",
                "full_name",
                "role",
                "password1",
                "password2",
                "is_staff",
                "is_superuser",
                "is_active",
            ),
        }),
    )


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "location",
        "status",
        "start_date",
        "end_date",
    )

    list_filter = ("status",)
    search_fields = ("title", "location")
    ordering = ("-created_at",)
@admin.register(Blog)
class BlogAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "is_published", "created_at")
    list_filter = ("is_published",)
    search_fields = ("title", "author")
    ordering = ("-created_at",)
@admin.register(Media)
class MediaAdmin(admin.ModelAdmin):
    list_display = ("title", "media_type", "is_published", "created_at")
    list_filter = ("media_type", "is_published")
    search_fields = ("title",)
    ordering = ("-created_at",)
@admin.register(Volunteer)
class VolunteerAdmin(admin.ModelAdmin):
    list_display = ("full_name", "email", "phone", "is_approved", "created_at")
    list_filter = ("is_approved",)
    search_fields = ("full_name", "email")
    ordering = ("-created_at",)

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("full_name", "email", "subject", "is_read", "created_at")
    list_filter = ("is_read",)
    search_fields = ("full_name", "email", "subject")
    ordering = ("-created_at",)

@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):

    list_display = (
        "full_name",
        "email",
        "donation_type",
        "amount",
        "payment_status",
        "subscription_status",
        "created_at",
    )

    list_filter = (
        "donation_type",
        "payment_status",
        "subscription_status",
    )

    search_fields = (
        "full_name",
        "email",
        "payment_id",
        "paypal_subscription_id",
    )

    ordering = ("-created_at",)
