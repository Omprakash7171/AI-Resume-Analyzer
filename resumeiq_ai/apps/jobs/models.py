import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings


class JobDescription(models.Model):
    SOURCE_CHOICES = [
        ('manual', 'Manual Entry'),
        ('url', 'URL Import'),
        ('file', 'File Upload'),
        ('api', 'API Import'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='job_descriptions')
    title = models.CharField(max_length=300)
    company = models.CharField(max_length=300, blank=True)
    location = models.CharField(max_length=200, blank=True)
    raw_text = models.TextField()
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='manual')
    source_url = models.URLField(blank=True)
    parsed_data = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'job_descriptions'
        verbose_name = _('Job Description')
        verbose_name_plural = _('Job Descriptions')
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['company']),
            models.Index(fields=['title']),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} at {self.company}' if self.company else self.title


class JobRequirement(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.ForeignKey(JobDescription, on_delete=models.CASCADE, related_name='requirements')
    category = models.CharField(max_length=100, choices=[
        ('skill', 'Skill'),
        ('experience', 'Experience'),
        ('education', 'Education'),
        ('certification', 'Certification'),
        ('responsibility', 'Responsibility'),
        ('qualification', 'Qualification'),
        ('other', 'Other'),
    ])
    text = models.TextField()
    is_required = models.BooleanField(default=True)
    importance = models.IntegerField(default=5, help_text='Importance 1-10')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'job_requirements'


class JobKeyword(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    job = models.ForeignKey(JobDescription, on_delete=models.CASCADE, related_name='keywords')
    word = models.CharField(max_length=200)
    frequency = models.IntegerField(default=1)
    importance = models.FloatField(default=0.5)
    category = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'job_keywords'
        indexes = [
            models.Index(fields=['job', 'word']),
            models.Index(fields=['word']),
        ]


class JobRecommendation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='job_recommendations')
    title = models.CharField(max_length=300)
    company = models.CharField(max_length=300, blank=True)
    location = models.CharField(max_length=200, blank=True)
    url = models.URLField(blank=True)
    match_score = models.FloatField(default=0)
    matched_skills = models.JSONField(default=list, blank=True)
    missing_skills = models.JSONField(default=list, blank=True)
    is_applied = models.BooleanField(default=False)
    is_saved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'job_recommendations'
        indexes = [
            models.Index(fields=['user', '-match_score']),
        ]
