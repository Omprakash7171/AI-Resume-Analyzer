from django.urls import path
from . import views

app_name = 'api_resumes'

urlpatterns = [
    path('upload/', views.ResumeUploadView.as_view(), name='upload'),
    path('', views.ResumeListView.as_view(), name='list'),
    path('<uuid:pk>/', views.ResumeDetailView.as_view(), name='detail'),
]
