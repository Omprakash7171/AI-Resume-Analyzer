from django.urls import path
from . import views
from rest_framework_simplejwt.views import TokenRefreshView

app_name = 'api_auth'

urlpatterns = [
    path('register/', views.RegisterView.as_view(), name='register'),
    path('login/', views.LoginView.as_view(), name='login'),
    path('logout/', views.LogoutView.as_view(), name='logout'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('me/', views.UserDetailView.as_view(), name='user_detail'),
    path('profile/', views.ProfileView.as_view(), name='profile'),
    path('password/change/', views.PasswordChangeView.as_view(), name='password_change'),
    path('skills/', views.SkillListView.as_view(), name='skill_list'),
    path('audit-logs/', views.AuditLogListView.as_view(), name='audit_logs'),
]
