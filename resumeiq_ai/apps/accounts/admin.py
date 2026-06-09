from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from .models import User, Profile, Skill, AuditLog


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['email', 'username', 'is_active', 'is_staff', 'analysis_count', 'created_at']
    list_filter = ['is_active', 'is_staff', 'is_superuser', 'created_at']
    search_fields = ['email', 'username', 'phone']
    ordering = ['-created_at']
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        (_('Personal Info'), {'fields': ('username', 'phone', 'avatar', 'job_title', 'company')}),
        (_('Social'), {'fields': ('linkedin_url', 'github_url', 'portfolio_url')}),
        (_('Preferences'), {'fields': ('dark_mode', 'email_notifications', 'preferred_language')}),
        (_('Usage'), {'fields': ('analysis_count', 'api_usage_today', 'last_api_usage_date')}),
        (_('Permissions'), {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        (_('Important dates'), {'fields': ('last_login', 'date_joined')}),
    )
    readonly_fields = ['analysis_count', 'api_usage_today', 'last_api_usage_date', 'created_at', 'updated_at']


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'headline', 'industry', 'target_role', 'experience_years', 'is_actively_looking']
    list_filter = ['industry', 'is_actively_looking', 'open_to_remote']
    search_fields = ['user__email', 'headline', 'target_role']


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'demand_score']
    list_filter = ['category']
    search_fields = ['name']


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'action', 'entity_type', 'created_at']
    list_filter = ['action', 'created_at']
    search_fields = ['user__email', 'entity_type', 'description']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'
