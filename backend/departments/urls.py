from django.urls import path
from . import views

urlpatterns = [
    path('departments/', views.department_list, name='department-list'),
    path('dashboard/<str:department_slug>/', views.dashboard_stats, name='dashboard-stats'),
]