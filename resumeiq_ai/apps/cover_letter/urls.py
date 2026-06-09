from django.urls import path
from . import views

app_name = 'cover_letter'

urlpatterns = [
    path('', views.list_view, name='list'),
    path('generate/<uuid:analysis_id>/', views.generate_view, name='generate'),
]
