from django.urls import path
from . import views_security

urlpatterns = [
    path('security/dashboard/', views_security.security_dashboard, name='security-dashboard'),
    path('security/audit-logs/', views_security.audit_logs, name='audit-logs'),
    path('security/data-access-report/', views_security.data_access_report, name='data-access-report'),
]