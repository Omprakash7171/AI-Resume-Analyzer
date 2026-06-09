from django.urls import path
from . import views

app_name = 'analysis'

urlpatterns = [
    path('new/', views.new_analysis_view, name='new'),
    path('new/resume/<uuid:resume_id>/', views.new_analysis_view, name='new_with_resume'),
    path('new/job/<uuid:job_id>/', views.new_analysis_view, name='new_with_job'),
    path('new/resume/<uuid:resume_id>/job/<uuid:job_id>/', views.new_analysis_view, name='new_with_both'),
    path('<uuid:analysis_id>/', views.analysis_detail_view, name='detail'),
    path('<uuid:analysis_id>/delete/', views.analysis_delete_view, name='delete'),
    path('<uuid:analysis_id>/pdf/', views.report_pdf_view, name='pdf'),
    path('', views.analysis_list_view, name='list'),
    path('shared/<uuid:share_token>/', views.shared_report_view, name='shared'),
    path('tools/compare/', views.compare_view, name='compare'),
]
