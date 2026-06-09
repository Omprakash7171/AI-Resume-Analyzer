import uuid
import hashlib
import os
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _
from django.core.validators import FileExtensionValidator
from django.utils import timezone
from .managers import UserManager

class User(AbstractUser):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(_('email address'), unique=True)
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    job_title = models.CharField(max_length=200, blank=True)
    company = models.CharField(max_length=200, blank=True)
    bio = models.TextField(blank=True)
    linkedin_url = models.URLField(blank=True)
    github_url = models.URLField(blank=True)
    portfolio_url = models.URLField(blank=True)
    is_email_verified = models.BooleanField(default=False)
    is_profile_complete = models.BooleanField(default=False)
    onboarding_completed = models.BooleanField(default=False)
    preferred_language = models.CharField(max_length=10, default='en')
    dark_mode = models.BooleanField(default=False)
    email_notifications = models.BooleanField(default=True)
    analysis_count = models.IntegerField(default=0)
    api_usage_today = models.IntegerField(default=0)
    last_api_usage_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        db_table = 'users'
        verbose_name = _('User')
        verbose_name_plural = _('Users')
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['is_active']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return self.email

    def increment_analysis_count(self):
        self.analysis_count += 1
        self.save(update_fields=['analysis_count'])

    def track_api_usage(self):
        today = timezone.now().date()
        if self.last_api_usage_date != today:
            self.api_usage_today = 1
            self.last_api_usage_date = today
        else:
            self.api_usage_today += 1
        self.save(update_fields=['api_usage_today', 'last_api_usage_date'])

class Profile(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    headline = models.CharField(max_length=200, blank=True)
    summary = models.TextField(blank=True)
    skills = models.ManyToManyField('Skill', related_name='profiles', blank=True)
    experience_years = models.DecimalField(max_digits=4, decimal_places=1, default=0)
    education_level = models.CharField(max_length=100, blank=True)
    industry = models.CharField(max_length=100, blank=True)
    target_role = models.CharField(max_length=200, blank=True)
    preferred_locations = models.TextField(blank=True)
    salary_expectation = models.CharField(max_length=100, blank=True)
    open_to_remote = models.BooleanField(default=True)
    open_to_relocate = models.BooleanField(default=False)
    is_actively_looking = models.BooleanField(default=True)
    resume_count = models.IntegerField(default=0)
    last_active = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'profiles'
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['industry']),
            models.Index(fields=['target_role']),
        ]

class Skill(models.Model):
    SKILL_CATEGORIES = [
        ('technical', 'Technical'),
        ('soft', 'Soft Skills'),
        ('domain', 'Domain Knowledge'),
        ('language', 'Language'),
        ('certification', 'Certification'),
        ('tool', 'Tool'),
        ('other', 'Other'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200, unique=True)
    category = models.CharField(max_length=50, choices=SKILL_CATEGORIES, default='technical')
    aliases = models.TextField(blank=True, help_text='Comma-separated alternative names')
    demand_score = models.FloatField(default=0, help_text='Market demand score 0-100')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'skills'
        verbose_name = _('Skill')
        verbose_name_plural = _('Skills')
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['category']),
        ]

    def __str__(self):
        return self.name

class AuditLog(models.Model):
    ACTION_TYPES = [
        ('create', 'Create'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('view', 'View'),
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('upload', 'Upload'),
        ('download', 'Download'),
        ('analyze', 'Analyze'),
        ('export', 'Export'),
        ('share', 'Share'),
        ('other', 'Other'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='audit_logs')
    action = models.CharField(max_length=20, choices=ACTION_TYPES)
    entity_type = models.CharField(max_length=100)
    entity_id = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'audit_logs'
        verbose_name = _('Audit Log')
        verbose_name_plural = _('Audit Logs')
        indexes = [
            models.Index(fields=['user']),
            models.Index(fields=['action']),
            models.Index(fields=['created_at']),
            models.Index(fields=['entity_type', 'entity_id']),
        ]
        ordering = ['-created_at']
