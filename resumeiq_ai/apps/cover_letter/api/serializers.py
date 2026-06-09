from rest_framework import serializers
from apps.analysis.models import CoverLetter


class CoverLetterSerializer(serializers.ModelSerializer):
    class Meta:
        model = CoverLetter
        fields = '__all__'
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']
