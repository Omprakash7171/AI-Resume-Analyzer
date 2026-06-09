from rest_framework import generics, views, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Avg, Count, Sum
from django.utils import timezone
from datetime import timedelta
from apps.analysis.models import Analysis
from apps.resumes.models import Resume
from ..models import UserActivity, DashboardPreference
from .serializers import UserActivitySerializer, DashboardStatsSerializer, DashboardPreferenceSerializer


class DashboardStatsView(views.APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        analyses = Analysis.objects.filter(user=user)
        completed = analyses.filter(status='completed')

        thirty_days_ago = timezone.now() - timedelta(days=30)
        analyses_this_month = analyses.filter(created_at__gte=thirty_days_ago).count()

        total_matched = 0
        total_missing = 0
        for a in completed:
            total_matched += len(a.matched_skills)
            total_missing += len(a.missing_skills)

        data = {
            'total_analyses': analyses.count(),
            'avg_ats_score': round(completed.aggregate(Avg('ats_score'))['ats_score__avg'] or 0, 1),
            'resume_count': Resume.objects.filter(user=user, is_active=True).count(),
            'total_skills_matched': total_matched,
            'total_skills_missing': total_missing,
            'analyses_this_month': analyses_this_month,
        }
        return Response(data)


class RecentActivityView(generics.ListAPIView):
    serializer_class = UserActivitySerializer
    pagination_class = None

    def get_queryset(self):
        return UserActivity.objects.filter(user=self.request.user)[:20]


class DashboardPreferenceView(generics.RetrieveUpdateAPIView):
    serializer_class = DashboardPreferenceSerializer

    def get_object(self):
        obj, _ = DashboardPreference.objects.get_or_create(user=self.request.user)
        return obj


class ScoreTrendView(views.APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        analyses = Analysis.objects.filter(
            user=request.user, status='completed'
        ).values('created_at', 'ats_score').order_by('created_at')[:30]
        return Response(list(analyses))
