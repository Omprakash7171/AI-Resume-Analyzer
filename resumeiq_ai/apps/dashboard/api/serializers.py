from rest_framework import serializers
from ..models import UserActivity, DashboardPreference


class UserActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = UserActivity
        fields = '__all__'
        read_only_fields = ['id', 'user', 'created_at']


class DashboardPreferenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = DashboardPreference
        fields = '__all__'
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


class DashboardStatsSerializer(serializers.Serializer):
    total_analyses = serializers.IntegerField()
    avg_ats_score = serializers.FloatField()
    resume_count = serializers.IntegerField()
    total_skills_matched = serializers.IntegerField()
    total_skills_missing = serializers.IntegerField()
    analyses_this_month = serializers.IntegerField()
