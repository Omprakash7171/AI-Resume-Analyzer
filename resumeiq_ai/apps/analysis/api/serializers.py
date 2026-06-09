from rest_framework import serializers
from ..models import Analysis, AnalysisReport, ScoreBreakdown, SkillAnalysis, CoverLetter, InterviewQuestion
from apps.jobs.api.serializers import JobDescriptionSerializer
from apps.resumes.api.serializers import ResumeListSerializer


class AnalysisListSerializer(serializers.ModelSerializer):
    resume_title = serializers.CharField(source='resume.title', read_only=True)
    job_title = serializers.CharField(source='job_description.title', read_only=True)
    job_company = serializers.CharField(source='job_description.company', read_only=True)

    class Meta:
        model = Analysis
        fields = [
            'id', 'resume_title', 'job_title', 'job_company',
            'status', 'progress', 'ats_score', 'match_percentage',
            'recruiter_recommendation', 'created_at', 'is_favorite',
        ]
        read_only_fields = ['id', 'created_at']


class AnalysisDetailSerializer(serializers.ModelSerializer):
    resume = ResumeListSerializer(read_only=True)
    job_description = JobDescriptionSerializer(read_only=True)

    class Meta:
        model = Analysis
        fields = '__all__'
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class AnalysisReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = AnalysisReport
        fields = '__all__'
        read_only_fields = ['id', 'analysis', 'created_at', 'updated_at']


class ScoreBreakdownSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScoreBreakdown
        fields = '__all__'


class SkillAnalysisSerializer(serializers.ModelSerializer):
    class Meta:
        model = SkillAnalysis
        fields = '__all__'


class CoverLetterSerializer(serializers.ModelSerializer):
    class Meta:
        model = CoverLetter
        fields = '__all__'
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class InterviewQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterviewQuestion
        fields = '__all__'
        read_only_fields = ['id', 'user', 'created_at']


class AnalysisCreateSerializer(serializers.Serializer):
    resume_id = serializers.UUIDField()
    job_id = serializers.UUIDField()
