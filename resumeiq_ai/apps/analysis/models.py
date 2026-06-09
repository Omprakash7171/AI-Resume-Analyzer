import uuid
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.conf import settings


class Analysis(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='analyses')
    resume = models.ForeignKey('resumes.Resume', on_delete=models.CASCADE, related_name='analyses')
    job_description = models.ForeignKey('jobs.JobDescription', on_delete=models.CASCADE, related_name='analyses')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    progress = models.IntegerField(default=0, help_text='Progress percentage 0-100')

    ats_score = models.FloatField(null=True, blank=True)
    match_percentage = models.FloatField(null=True, blank=True)
    interview_readiness = models.FloatField(null=True, blank=True)
    recruiter_recommendation = models.CharField(
        max_length=20,
        choices=[
            ('strong', 'Strong Match'),
            ('moderate', 'Moderate Match'),
            ('weak', 'Weak Match'),
        ],
        blank=True,
    )

    skills_match_score = models.FloatField(null=True, blank=True)
    experience_match_score = models.FloatField(null=True, blank=True)
    keyword_match_score = models.FloatField(null=True, blank=True)
    education_match_score = models.FloatField(null=True, blank=True)
    resume_quality_score = models.FloatField(null=True, blank=True)

    matched_skills = models.JSONField(default=list, blank=True)
    missing_skills = models.JSONField(default=list, blank=True)
    matched_keywords = models.JSONField(default=list, blank=True)
    missing_keywords = models.JSONField(default=list, blank=True)
    strengths = models.JSONField(default=list, blank=True)
    weaknesses = models.JSONField(default=list, blank=True)
    suggestions = models.JSONField(default=list, blank=True)
    keyword_suggestions = models.JSONField(default=list, blank=True)
    detailed_analysis = models.JSONField(default=dict, blank=True)

    ai_model_used = models.CharField(max_length=100, blank=True)
    tokens_used = models.IntegerField(default=0)
    processing_time = models.FloatField(null=True, blank=True, help_text='Seconds')

    error_message = models.TextField(blank=True)
    is_favorite = models.BooleanField(default=False)
    share_token = models.UUIDField(default=uuid.uuid4, unique=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'analyses'
        verbose_name = _('Analysis')
        verbose_name_plural = _('Analyses')
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['status']),
            models.Index(fields=['ats_score']),
            models.Index(fields=['share_token']),
            models.Index(fields=['is_favorite']),
        ]
        ordering = ['-created_at']

    def __str__(self):
        return f'Analysis {self.id} - {self.user.email}'


class AnalysisReport(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    analysis = models.OneToOneField(Analysis, on_delete=models.CASCADE, related_name='report')
    report_data = models.JSONField(default=dict)
    pdf_file = models.FileField(upload_to='reports/', blank=True, null=True)
    html_content = models.TextField(blank=True)
    is_downloaded = models.BooleanField(default=False)
    download_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'analysis_reports'

    def __str__(self):
        return f'Report for Analysis {self.analysis.id}'


class ScoreBreakdown(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    analysis = models.ForeignKey(Analysis, on_delete=models.CASCADE, related_name='score_breakdowns')
    category = models.CharField(max_length=50, choices=[
        ('skills', 'Skills Match'),
        ('experience', 'Experience Match'),
        ('keywords', 'Keyword Match'),
        ('education', 'Education Match'),
        ('quality', 'Resume Quality'),
    ])
    score = models.FloatField()
    max_score = models.FloatField(default=100)
    weight = models.FloatField()
    weighted_score = models.FloatField()
    details = models.JSONField(default=dict, blank=True)
    improvement_tips = models.TextField(blank=True)

    class Meta:
        db_table = 'score_breakdowns'
        indexes = [
            models.Index(fields=['analysis', 'category']),
        ]


class SkillAnalysis(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    analysis = models.ForeignKey(Analysis, on_delete=models.CASCADE, related_name='skill_analyses')
    skill_name = models.CharField(max_length=200)
    is_matched = models.BooleanField(default=False)
    is_required = models.BooleanField(default=False)
    demand_score = models.FloatField(default=0)
    proficiency_in_resume = models.CharField(max_length=50, blank=True)
    importance_in_job = models.IntegerField(default=5)
    suggestion = models.TextField(blank=True)

    class Meta:
        db_table = 'skill_analyses'
        indexes = [
            models.Index(fields=['analysis', 'skill_name']),
        ]


class CoverLetter(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cover_letters')
    analysis = models.ForeignKey(Analysis, on_delete=models.SET_NULL, null=True, blank=True, related_name='cover_letters')
    resume = models.ForeignKey('resumes.Resume', on_delete=models.CASCADE, related_name='cover_letters')
    job_description = models.ForeignKey('jobs.JobDescription', on_delete=models.CASCADE, related_name='cover_letters')
    content = models.TextField()
    tone = models.CharField(max_length=50, default='professional')
    word_count = models.IntegerField(default=0)
    is_generated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'cover_letters'


class InterviewQuestion(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='interview_questions')
    analysis = models.ForeignKey(Analysis, on_delete=models.SET_NULL, null=True, blank=True, related_name='interview_questions')
    question = models.TextField()
    answer_tips = models.TextField(blank=True)
    category = models.CharField(max_length=100, choices=[
        ('technical', 'Technical'),
        ('behavioral', 'Behavioral'),
        ('experience', 'Experience-Based'),
        ('situational', 'Situational'),
        ('general', 'General'),
    ])
    difficulty = models.CharField(max_length=20, choices=[
        ('easy', 'Easy'), ('medium', 'Medium'), ('hard', 'Hard'),
    ])
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'interview_questions'
