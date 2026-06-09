import uuid
from django.db import models
from django.conf import settings


class UserActivity(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='activities')
    activity_type = models.CharField(max_length=50, choices=[
        ('upload', 'Upload Resume'),
        ('analyze', 'Run Analysis'),
        ('download', 'Download Report'),
        ('cover_letter', 'Generate Cover Letter'),
        ('interview', 'Generate Questions'),
        ('compare', 'Compare Versions'),
        ('share', 'Share Report'),
        ('update', 'Update Profile'),
    ])
    description = models.CharField(max_length=300)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'user_activities'
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['activity_type']),
        ]
        ordering = ['-created_at']


class DashboardPreference(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='dashboard_prefs')
    show_welcome = models.BooleanField(default=True)
    show_tips = models.BooleanField(default=True)
    chart_type = models.CharField(max_length=20, default='bar')
    widgets_order = models.JSONField(default=list, blank=True)
    hidden_widgets = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'dashboard_preferences'
