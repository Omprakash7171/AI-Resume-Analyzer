from django.urls import path
from . import views

app_name = 'jobs'

urlpatterns = [
    path('create/', views.create_view, name='create'),
    path('', views.list_view, name='list'),
    path('<uuid:job_id>/', views.detail_view, name='detail'),
]
