from django.contrib import admin

from .models import OTPVerification, User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
	list_display = ("username", "email", "is_verified", "has_voted", "is_staff")
	search_fields = ("username", "email")
	list_filter = ("is_verified", "has_voted", "is_staff")


@admin.register(OTPVerification)
class OTPVerificationAdmin(admin.ModelAdmin):
	list_display = ("user", "created_at", "expires_at", "is_used")
	search_fields = ("user__email", "user__username")
	list_filter = ("is_used",)
