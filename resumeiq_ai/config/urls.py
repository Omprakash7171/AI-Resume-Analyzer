from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import render
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView

def landing_view(request):
    return render(request, 'pages/landing.html')

def handler404(request, exception):
    return render(request, 'pages/404.html', status=404)

def handler500(request):
    return render(request, 'pages/500.html', status=500)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api-auth/', include('rest_framework.urls')),

    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),

    path('', landing_view, name='landing'),
    path('accounts/', include('apps.accounts.urls', namespace='accounts')),
    path('dashboard/', include('apps.dashboard.urls', namespace='dashboard')),
    path('resumes/', include('apps.resumes.urls', namespace='resumes')),
    path('jobs/', include('apps.jobs.urls', namespace='jobs')),
    path('analysis/', include('apps.analysis.urls', namespace='analysis')),
    path('notifications/', include('apps.notifications.urls', namespace='notifications')),
    path('cover-letter/', include('apps.cover_letter.urls', namespace='cover_letter')),
    path('interview/', include('apps.interview.urls', namespace='interview')),

    path('api/auth/', include('apps.accounts.api.urls', namespace='api_auth')),
    path('api/resumes/', include('apps.resumes.api.urls', namespace='api_resumes')),
    path('api/jobs/', include('apps.jobs.api.urls', namespace='api_jobs')),
    path('api/analysis/', include('apps.analysis.api.urls', namespace='api_analysis')),
    path('api/dashboard/', include('apps.dashboard.api.urls', namespace='api_dashboard')),
    path('api/notifications/', include('apps.notifications.api.urls', namespace='api_notifications')),
    path('api/cover-letter/', include('apps.cover_letter.api.urls', namespace='api_cover_letter')),
    path('api/interview/', include('apps.interview.api.urls', namespace='api_interview')),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
