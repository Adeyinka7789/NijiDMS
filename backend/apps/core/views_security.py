from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Count
from django.utils import timezone
from datetime import timedelta
from .models import AuditLog, DataAccessLog, SecurityConfig
from .permissions import IsChairman, IsDataManager

@api_view(['GET'])
@permission_classes([IsChairman | IsDataManager])
def security_dashboard(request):
    """Security overview dashboard"""
    # Time periods
    today = timezone.now().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    # Audit log statistics
    total_audits = AuditLog.objects.count()
    audits_today = AuditLog.objects.filter(created_at__date=today).count()
    audits_this_week = AuditLog.objects.filter(created_at__date__gte=week_ago).count()
    
    # Action distribution
    action_distribution = AuditLog.objects.values('action').annotate(
        count=Count('id')
    ).order_by('-count')
    
    # User activity
    user_activity = AuditLog.objects.filter(
        created_at__date__gte=week_ago
    ).values('user__username').annotate(
        count=Count('id')
    ).order_by('-count')[:10]
    
    # Failed login attempts
    failed_logins = AuditLog.objects.filter(
        action='LOGIN',
        description__icontains='failed'
    ).filter(created_at__date__gte=week_ago).count()
    
    # Data access patterns
    data_access = DataAccessLog.objects.filter(
        created_at__date__gte=week_ago
    ).values('user__username', 'access_type').annotate(
        count=Count('id')
    ).order_by('-count')
    
    return Response({
        'success': True,
        'data': {
            'overview': {
                'total_audits': total_audits,
                'audits_today': audits_today,
                'audits_this_week': audits_this_week,
                'failed_logins_week': failed_logins,
            },
            'action_distribution': list(action_distribution),
            'user_activity': list(user_activity),
            'data_access_patterns': list(data_access),
        }
    })

@api_view(['GET'])
@permission_classes([IsChairman | IsDataManager])
def audit_logs(request):
    """Get audit logs with filtering"""
    logs = AuditLog.objects.all().select_related('user')
    
    # Apply filters
    action = request.GET.get('action')
    user_id = request.GET.get('user_id')
    resource_type = request.GET.get('resource_type')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    
    if action:
        logs = logs.filter(action=action)
    if user_id:
        logs = logs.filter(user_id=user_id)
    if resource_type:
        logs = logs.filter(resource_type=resource_type)
    if date_from:
        logs = logs.filter(created_at__date__gte=date_from)
    if date_to:
        logs = logs.filter(created_at__date__lte=date_to)
    
    # Pagination
    page_size = min(int(request.GET.get('page_size', 50)), 100)
    page = int(request.GET.get('page', 1))
    start = (page - 1) * page_size
    end = start + page_size
    
    total_count = logs.count()
    paginated_logs = logs.order_by('-created_at')[start:end]
    
    # Serialize data
    log_data = []
    for log in paginated_logs:
        log_data.append({
            'id': str(log.id),
            'timestamp': log.created_at.isoformat(),
            'user': log.user.username if log.user else 'System',
            'action': log.action,
            'resource_type': log.resource_type,
            'resource_id': log.resource_id,
            'description': log.description,
            'ip_address': log.ip_address,
        })
    
    return Response({
        'success': True,
        'data': log_data,
        'total_count': total_count,
        'page': page,
        'page_size': page_size,
    })

@api_view(['GET'])
@permission_classes([IsChairman | IsDataManager])
def data_access_report(request):
    """Generate data access report"""
    days = int(request.GET.get('days', 30))
    date_from = timezone.now().date() - timedelta(days=days)
    
    access_logs = DataAccessLog.objects.filter(
        created_at__date__gte=date_from
    ).select_related('user', 'data_entry')
    
    # Summary by user
    user_summary = access_logs.values(
        'user__username', 'user__role', 'access_type'
    ).annotate(
        count=Count('id')
    ).order_by('-count')
    
    # Summary by department
    dept_summary = access_logs.values(
        'data_entry__department__name'
    ).annotate(
        count=Count('id')
    ).order_by('-count')
    
    # Recent sensitive accesses
    recent_sensitive = access_logs.filter(
        accessed_fields__contains=['salary', 'personal', 'confidential']
    ).order_by('-created_at')[:10]
    
    recent_data = []
    for access in recent_sensitive:
        recent_data.append({
            'user': access.user.username,
            'data_entry': access.data_entry.reference_number,
            'access_type': access.access_type,
            'timestamp': access.created_at.isoformat(),
            'accessed_fields': access.accessed_fields,
        })
    
    return Response({
        'success': True,
        'data': {
            'period': f'Last {days} days',
            'user_summary': list(user_summary),
            'department_summary': list(dept_summary),
            'recent_sensitive_access': recent_data,
        }
    })