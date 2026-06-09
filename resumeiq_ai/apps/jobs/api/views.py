from rest_framework import generics
from ..models import JobDescription
from .serializers import JobDescriptionSerializer, JobDescriptionCreateSerializer


class JobCreateView(generics.CreateAPIView):
    serializer_class = JobDescriptionCreateSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class JobListView(generics.ListAPIView):
    serializer_class = JobDescriptionSerializer

    def get_queryset(self):
        return JobDescription.objects.filter(user=self.request.user, is_active=True)


class JobDetailView(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = JobDescriptionSerializer

    def get_queryset(self):
        return JobDescription.objects.filter(user=self.request.user)
