from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'is_admin_user', 'is_staff', 'created_at')
    search_fields = ('username', 'email')
    fieldsets = UserAdmin.fieldsets + (
        ('Platform Info', {'fields': ('is_admin_user', 'phone_number')}),
    )