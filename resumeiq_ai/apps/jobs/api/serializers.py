from rest_framework import serializers
from ..models import JobDescription, JobRequirement, JobKeyword, JobRecommendation


class JobDescriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobDescription
        fields = '__all__'
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class JobRequirementSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobRequirement
        fields = '__all__'
        read_only_fields = ['id', 'job', 'created_at']


class JobKeywordSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobKeyword
        fields = '__all__'
        read_only_fields = ['id', 'job', 'created_at']


class JobRecommendationSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobRecommendation
        fields = '__all__'
        read_only_fields = ['id', 'user', 'created_at']


class JobDescriptionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobDescription
        fields = ['title', 'company', 'location', 'raw_text', 'source', 'source_url']
