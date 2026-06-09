import hashlib
import os
from rest_framework import status, generics, permissions, views
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.conf import settings
from ..models import Resume
from ..parser import ResumeParser
from .serializers import ResumeListSerializer, ResumeDetailSerializer, ResumeUploadSerializer


class ResumeUploadView(generics.CreateAPIView):
    serializer_class = ResumeUploadSerializer
    parser_classes = [MultiPartParser, FormParser]

    def perform_create(self, serializer):
        resume = serializer.save(user=self.request.user)
        file = self.request.FILES.get('file')

        if file:
            file_content = file.read()
            resume.file_hash = hashlib.sha256(file_content).hexdigest()
            file.seek(0)
            resume.file_size = file.size

            ext = os.path.splitext(file.name)[1].lower().replace('.', '')
            resume.file_format = ext

            temp_path = resume.file.path
            raw_text = ResumeParser.parse(temp_path)
            if raw_text:
                resume.raw_text = raw_text
                resume.word_count = len(raw_text.split())
                resume.page_count = ResumeParser.estimate_page_count(raw_text)
                resume.status = 'completed'
            else:
                resume.status = 'failed'

            resume.save()


class ResumeListView(generics.ListAPIView):
    serializer_class = ResumeListSerializer

    def get_queryset(self):
        return Resume.objects.filter(user=self.request.user, is_active=True)


class ResumeDetailView(generics.RetrieveDestroyAPIView):
    serializer_class = ResumeDetailSerializer

    def get_queryset(self):
        return Resume.objects.filter(user=self.request.user)

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save()
