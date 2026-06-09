from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Q
from django.utils import timezone
from apps.analysis.models import Analysis
from apps.resumes.models import Resume
from apps.notifications.models import Notification
from apps.dashboard.models import UserActivity


@login_required
def home_view(request):
    user = request.user
    analyses = Analysis.objects.filter(user=user)
    recent_analyses = analyses.order_by('-created_at')[:5]

    total_analyses = analyses.count()
    completed_analyses = analyses.filter(status='completed')
    avg_ats_score = completed_analyses.aggregate(Avg('ats_score'))['ats_score__avg'] or 0

    resume_count = Resume.objects.filter(user=user, is_active=True).count()
    unread_notifications = Notification.objects.filter(user=user, is_read=False).count()
    recent_activities = UserActivity.objects.filter(user=user)[:10]

    missing_skills = []
    skill_count = {}
    for a in completed_analyses:
        for skill in a.missing_skills:
            skill_count[skill] = skill_count.get(skill, 0) + 1
    missing_skills = sorted(skill_count.items(), key=lambda x: x[1], reverse=True)[:10]

    scores_over_time = list(
        completed_analyses.values('created_at', 'ats_score').order_by('created_at')[:20]
    )

    score_distribution = {
        'excellent': completed_analyses.filter(ats_score__gte=80).count(),
        'good': completed_analyses.filter(ats_score__gte=60, ats_score__lt=80).count(),
        'average': completed_analyses.filter(ats_score__gte=40, ats_score__lt=60).count(),
        'poor': completed_analyses.filter(ats_score__lt=40).count(),
    }

    return render(request, 'dashboard/home.html', {
        'total_analyses': total_analyses,
        'avg_ats_score': round(avg_ats_score, 1),
        'resume_count': resume_count,
        'unread_notifications': unread_notifications,
        'recent_analyses': recent_analyses,
        'recent_activities': recent_activities,
        'missing_skills': missing_skills,
        'scores_over_time': scores_over_time,
        'score_distribution': score_distribution,
        'page_title': 'Dashboard',
    })
