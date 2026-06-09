from django.urls import path
from . import views

app_name = 'resumes'

urlpatterns = [
    path('upload/', views.upload_view, name='upload'),
    path('', views.list_view, name='list'),
    path('<uuid:resume_id>/', views.detail_view, name='detail'),
    path('<uuid:resume_id>/delete/', views.delete_view, name='delete'),
]
