from rest_framework import serializers
from ..models import Resume, ResumeEducation, ResumeExperience, ResumeProject, ResumeCertification, ResumeSkill, ResumeVersion


class ResumeEducationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeEducation
        fields = '__all__'
        read_only_fields = ['id', 'resume', 'created_at']


class ResumeExperienceSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeExperience
        fields = '__all__'
        read_only_fields = ['id', 'resume', 'created_at']


class ResumeProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeProject
        fields = '__all__'
        read_only_fields = ['id', 'resume', 'created_at']


class ResumeCertificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeCertification
        fields = '__all__'
        read_only_fields = ['id', 'resume', 'created_at']


class ResumeSkillSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeSkill
        fields = '__all__'
        read_only_fields = ['id', 'resume', 'created_at']


class ResumeListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resume
        fields = ['id', 'title', 'file_format', 'file_size', 'word_count', 'page_count', 'status', 'analysis_count', 'created_at']
        read_only_fields = ['id', 'status', 'analysis_count', 'created_at']


class ResumeDetailSerializer(serializers.ModelSerializer):
    education = ResumeEducationSerializer(many=True, read_only=True)
    experience = ResumeExperienceSerializer(many=True, read_only=True)
    projects = ResumeProjectSerializer(many=True, read_only=True)
    certifications = ResumeCertificationSerializer(many=True, read_only=True)
    resume_skills = ResumeSkillSerializer(many=True, read_only=True)

    class Meta:
        model = Resume
        fields = '__all__'
        read_only_fields = ['id', 'user', 'status', 'file_hash', 'analysis_count', 'created_at', 'updated_at']


class ResumeUploadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resume
        fields = ['id', 'title', 'file', 'file_format', 'file_size', 'status', 'created_at']
        read_only_fields = ['id', 'file_format', 'file_size', 'status', 'created_at']


class ResumeVersionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeVersion
        fields = '__all__'
        read_only_fields = ['id', 'resume', 'created_at']
