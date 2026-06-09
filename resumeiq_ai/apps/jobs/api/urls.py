from django.urls import path
from . import views

app_name = 'api_jobs'

urlpatterns = [
    path('create/', views.JobCreateView.as_view(), name='create'),
    path('', views.JobListView.as_view(), name='list'),
    path('<uuid:pk>/', views.JobDetailView.as_view(), name='detail'),
]
