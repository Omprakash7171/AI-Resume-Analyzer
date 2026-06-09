from django.urls import path
from . import views

app_name = 'api_dashboard'

urlpatterns = [
    path('stats/', views.DashboardStatsView.as_view(), name='stats'),
    path('activity/', views.RecentActivityView.as_view(), name='activity'),
    path('preferences/', views.DashboardPreferenceView.as_view(), name='preferences'),
    path('score-trend/', views.ScoreTrendView.as_view(), name='score_trend'),
]
