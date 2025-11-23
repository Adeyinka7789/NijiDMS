from django.urls import path
from . import views

urlpatterns = [
    path('data-entries/', views.data_entries_list, name='data-entries-list'),
    path('data-entries/bulk/', views.bulk_create_entries, name='bulk-create-entries'),  # ADD THIS
    path('data-entries/<uuid:entry_id>/', views.data_entry_detail, name='data-entry-detail'),
    path('data-entries/<uuid:entry_id>/submit/', views.submit_for_approval, name='submit-for-approval'),
    path('data-entries/recent/', views.recent_data_entries, name='recent-data-entries'),
    path('forms/', views.form_definitions, name='form-definitions'),
    path('dashboard/stats/', views.dashboard_stats, name='dashboard-stats'),
    path('analytics/department/', views.department_analytics, name='department-analytics'),
    path('analytics/department/<uuid:department_id>/', views.department_analytics, name='department-analytics-detail'),
    path('forms/create/', views.create_form_definition, name='create-form-definition'),
    path('forms/builder-fields/', views.form_builder_fields, name='form-builder-fields'),
    path('reports/generate/', views.generate_report, name='generate-report'),
]