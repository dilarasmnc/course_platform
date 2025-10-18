from django.contrib import admin
from .models import TutorProfile, StudentProfile

@admin.register(TutorProfile)
class TutorProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "user_username", "hourly_rate", "rating")
    list_select_related = ("user",)
    search_fields = ("user__username", "user__email")

    def user_username(self, obj):
        return obj.user.username
    user_username.short_description = "username"

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "grade_level")
    list_select_related = ("user",)
    search_fields = ("user__username", "user__email")
