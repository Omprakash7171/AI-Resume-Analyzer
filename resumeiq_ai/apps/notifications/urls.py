from django.urls import path
from . import views

app_name = 'notifications'

urlpatterns = [
    path('', views.list_view, name='list'),
    path('<uuid:notification_id>/read/', views.mark_read_view, name='mark_read'),
    path('mark-all-read/', views.mark_all_read_view, name='mark_all_read'),
    path('unread-count/', views.get_unread_count, name='unread_count'),
]
