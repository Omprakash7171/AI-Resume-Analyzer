from django.urls import path
from . import views

app_name = 'api_analysis'

urlpatterns = [
    path('create/', views.AnalysisCreateView.as_view(), name='create'),
    path('', views.AnalysisListView.as_view(), name='list'),
    path('<uuid:pk>/', views.AnalysisDetailView.as_view(), name='detail'),
    path('<uuid:pk>/report/', views.AnalysisReportView.as_view(), name='report'),
    path('<uuid:analysis_id>/cover-letter/', views.generate_cover_letter, name='cover_letter'),
    path('<uuid:analysis_id>/interview-questions/', views.generate_interview_questions, name='interview_questions'),
    path('cover-letters/', views.CoverLetterListView.as_view(), name='cover_letter_list'),
    path('interview-questions/', views.InterviewQuestionListView.as_view(), name='interview_question_list'),
]
