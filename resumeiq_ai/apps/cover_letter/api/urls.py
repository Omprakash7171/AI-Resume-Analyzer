from django.urls import path
from . import views

app_name = 'api_cover_letter'

urlpatterns = [
    path('', views.CoverLetterListView.as_view(), name='list'),
    path('generate/<uuid:analysis_id>/', views.CoverLetterGenerateView.as_view(), name='generate'),
]
