from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from core.models import Department, User
from .serializers import DepartmentSerializer

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def department_list(request):
    departments = Department.objects.filter(is_active=True)
    serializer = DepartmentSerializer(departments, many=True)
    return Response({
        'success': True,
        'data': serializer.data
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats(request, department_slug):
    try:
        department = Department.objects.get(slug=department_slug, is_active=True)
    except Department.DoesNotExist:
        return Response({
            'success': False,
            'error': {
                'code': 'DEPARTMENT_NOT_FOUND',
                'message': 'Department not found'
            }
        }, status=404)
    
    # Check if user has access to this department
    user = request.user
    if user.role not in ['CHAIRMAN', 'DATA_MANAGER'] and user.department != department:
        return Response({
            'success': False,
            'error': {
                'code': 'ACCESS_DENIED', 
                'message': 'You do not have access to this department'
            }
        }, status=403)
    
    # Get real stats (placeholder - implement based on your data models)
    stats = get_department_stats(department, user)
    
    return Response({
        'success': True,
        'data': stats
    })

def get_department_stats(department, user):
    # Placeholder - implement real stats calculation
    # This should query your actual data models
    return {
        'total_entries': 0,
        'approved_entries': 0,
        'pending_entries': 0,
        'error_entries': 0,
        'approval_rate': 0,
        'trend_data': [0, 0, 0, 0, 0, 0, 0],
        'quality_rate': 0,
        'downtime_percentage': 0,
        'trend_percentage': 0
    }