from django.urls import path
from . import views

app_name = 'api_interview'

urlpatterns = [
    path('', views.InterviewQuestionListView.as_view(), name='list'),
    path('generate/<uuid:analysis_id>/', views.InterviewQuestionGenerateView.as_view(), name='generate'),
]
