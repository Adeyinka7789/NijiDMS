from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.db import models
from django.utils import timezone
from django.db.models import Count, Sum, Avg, Q
from datetime import timedelta
from collections import defaultdict
from .models import DataEntry, FormDefinition, Attachment, Comment
from apps.core.models import Department
from .serializers import DataEntrySerializer, FormDefinitionSerializer, CommentSerializer

# ===== EXISTING VIEWS (Keep these) =====

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def data_entries_list(request):
    """List all data entries or create new entry"""
    if request.method == 'GET':
        # Get entries based on user role
        user = request.user
        
        if user.role in ['CHAIRMAN', 'DATA_MANAGER']:
            # Can see all departments
            entries = DataEntry.objects.all()
        else:
            # Can only see own department
            entries = DataEntry.objects.filter(department=user.department)
        
        # Apply filters
        status_filter = request.GET.get('status')
        entry_type = request.GET.get('entry_type')
        date_from = request.GET.get('date_from')
        date_to = request.GET.get('date_to')
        department_id = request.GET.get('department_id')
        search_query = request.GET.get('search')
        
        if status_filter:
            entries = entries.filter(status=status_filter)
        if entry_type:
            entries = entries.filter(entry_type=entry_type)
        if date_from:
            entries = entries.filter(entry_date__gte=date_from)
        if date_to:
            entries = entries.filter(entry_date__lte=date_to)
        if department_id and user.role in ['CHAIRMAN', 'DATA_MANAGER']:
            entries = entries.filter(department_id=department_id)
        
        # Enhanced search
        if search_query:
            entries = entries.filter(
                models.Q(reference_number__icontains=search_query) |
                models.Q(data__icontains=search_query) |
                models.Q(entry_type__icontains=search_query) |
                models.Q(department__name__icontains=search_query)
            )
        
        # Ordering
        order_by = request.GET.get('order_by', '-created_at')
        valid_order_fields = ['reference_number', 'entry_date', 'created_at', 'status', 'entry_type']
        if order_by.lstrip('-') in valid_order_fields:
            entries = entries.order_by(order_by)
        else:
            entries = entries.order_by('-created_at')
        
        # Pagination
        page_size = min(int(request.GET.get('page_size', 50)), 100)  # Max 100 per page
        page = int(request.GET.get('page', 1))
        start = (page - 1) * page_size
        end = start + page_size
        
        total_count = entries.count()
        paginated_entries = entries[start:end]
        
        serializer = DataEntrySerializer(paginated_entries, many=True)
        return Response({
            'success': True,
            'data': serializer.data,
            'total_count': total_count,
            'page': page,
            'page_size': page_size,
            'total_pages': (total_count + page_size - 1) // page_size if page_size > 0 else 0
        })
    
    elif request.method == 'POST':
        # Create new data entry
        serializer = DataEntrySerializer(data=request.data)
        if serializer.is_valid():
            # Set created_by and ensure department matches user's access
            user = request.user
            department_id = request.data.get('department')
            
            # Check department access
            if user.role not in ['CHAIRMAN', 'DATA_MANAGER'] and str(user.department.id) != department_id:
                return Response({
                    'success': False,
                    'error': 'You do not have access to this department'
                }, status=status.HTTP_403_FORBIDDEN)
            
            entry = serializer.save(created_by=user)
            return Response({
                'success': True,
                'data': DataEntrySerializer(entry).data,
                'message': 'Data entry created successfully'
            }, status=status.HTTP_201_CREATED)
        
        return Response({
            'success': False,
            'error': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def data_entry_detail(request, entry_id):
    """Get, update, or delete a specific data entry"""
    entry = get_object_or_404(DataEntry, id=entry_id)
    
    # Check permissions
    user = request.user
    if user.role not in ['CHAIRMAN', 'DATA_MANAGER'] and entry.department != user.department:
        return Response({
            'success': False,
            'error': 'You do not have access to this entry'
        }, status=status.HTTP_403_FORBIDDEN)
    
    if request.method == 'GET':
        serializer = DataEntrySerializer(entry)
        return Response({'success': True, 'data': serializer.data})
    
    elif request.method == 'PUT':
        # Only allow updates if not approved
        if entry.status == 'APPROVED':
            return Response({
                'success': False,
                'error': 'Cannot modify approved entries'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = DataEntrySerializer(entry, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'success': True,
                'data': serializer.data,
                'message': 'Entry updated successfully'
            })
        
        return Response({
            'success': False,
            'error': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'DELETE':
        # Only allow deletion if user has permission and entry is not approved
        if entry.status == 'APPROVED' and user.role not in ['CHAIRMAN', 'DATA_MANAGER']:
            return Response({
                'success': False,
                'error': 'Cannot delete approved entries'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        entry.delete()
        return Response({
            'success': True,
            'message': 'Entry deleted successfully'
        })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submit_for_approval(request, entry_id):
    """Submit a draft entry for approval"""
    entry = get_object_or_404(DataEntry, id=entry_id)
    
    # Check permissions and status
    if entry.department != request.user.department and request.user.role not in ['CHAIRMAN', 'DATA_MANAGER']:
        return Response({
            'success': False,
            'error': 'You do not have access to this entry'
        }, status=status.HTTP_403_FORBIDDEN)
    
    if entry.status != 'DRAFT':
        return Response({
            'success': False,
            'error': 'Only draft entries can be submitted for approval'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    entry.status = 'SUBMITTED'
    entry.submitted_at = timezone.now()
    entry.save()
    
    return Response({
        'success': True,
        'message': 'Entry submitted for approval',
        'data': DataEntrySerializer(entry).data
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def form_definitions(request):
    """Get form definitions for user's department"""
    user = request.user
    
    if user.role in ['CHAIRMAN', 'DATA_MANAGER']:
        forms = FormDefinition.objects.filter(is_active=True, is_published=True)
    else:
        forms = FormDefinition.objects.filter(department=user.department, is_active=True, is_published=True)
    
    serializer = FormDefinitionSerializer(forms, many=True)
    return Response({'success': True, 'data': serializer.data})

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def recent_data_entries(request):
    """Get recent data entries with department filter"""
    user = request.user
    
    # Base queryset based on user role
    if user.role in ['CHAIRMAN', 'DATA_MANAGER']:
        entries = DataEntry.objects.all()
    else:
        entries = DataEntry.objects.filter(department=user.department)
    
    # Department filter
    dept_filter = request.GET.get('dept')
    if dept_filter and user.role in ['CHAIRMAN', 'DATA_MANAGER']:
        entries = entries.filter(department__slug__iexact=dept_filter)
    
    # Get recent entries (last 10)
    recent_entries = entries.order_by('-created_at')[:10]
    
    serializer = DataEntrySerializer(recent_entries, many=True)
    return Response({
        'success': True,
        'data': serializer.data,
        'total_count': recent_entries.count()
    })

# ===== NEW DASHBOARD & ANALYTICS VIEWS =====

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats(request):
    """Get overall dashboard statistics"""
    user = request.user
    
    # Base queryset based on user role
    if user.role in ['CHAIRMAN', 'DATA_MANAGER']:
        entries = DataEntry.objects.all()
        departments = Department.objects.filter(is_active=True)
    else:
        entries = DataEntry.objects.filter(department=user.department)
        departments = Department.objects.filter(id=user.department.id, is_active=True)
    
    # Time periods
    today = timezone.now().date()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    # Overall statistics
    total_entries = entries.count()
    entries_today = entries.filter(created_at__date=today).count()
    entries_this_week = entries.filter(created_at__date__gte=week_ago).count()
    entries_this_month = entries.filter(created_at__date__gte=month_ago).count()
    
    # Status distribution
    status_counts = entries.values('status').annotate(count=Count('id'))
    status_data = {item['status']: item['count'] for item in status_counts}
    
    # Department-wise counts
    dept_counts = entries.values('department__name').annotate(count=Count('id'))
    department_data = {item['department__name']: item['count'] for item in dept_counts}
    
    # Recent activity
    recent_entries = entries.order_by('-created_at')[:5]
    recent_serializer = DataEntrySerializer(recent_entries, many=True)
    
    return Response({
        'success': True,
        'data': {
            'overview': {
                'total_entries': total_entries,
                'entries_today': entries_today,
                'entries_this_week': entries_this_week,
                'entries_this_month': entries_this_month,
                'total_departments': departments.count()
            },
            'status_distribution': status_data,
            'department_distribution': department_data,
            'recent_activity': recent_serializer.data
        }
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def department_analytics(request, department_id=None):
    """Get detailed analytics for a specific department or all departments"""
    user = request.user
    
    # Check permissions
    if department_id and user.role not in ['CHAIRMAN', 'DATA_MANAGER']:
        if str(user.department.id) != str(department_id):
            return Response({
                'success': False,
                'error': 'You do not have access to this department'
            }, status=status.HTTP_403_FORBIDDEN)
    
    # Build queryset
    if department_id:
        entries = DataEntry.objects.filter(department_id=department_id)
        department = get_object_or_404(Department, id=department_id)
    else:
        if user.role in ['CHAIRMAN', 'DATA_MANAGER']:
            entries = DataEntry.objects.all()
            department = None
        else:
            entries = DataEntry.objects.filter(department=user.department)
            department = user.department
    
    # Time-based analytics (last 30 days)
    date_30_days_ago = timezone.now().date() - timedelta(days=30)
    daily_counts = entries.filter(
        created_at__date__gte=date_30_days_ago
    ).extra({
        'date': "DATE(created_at)"
    }).values('date').annotate(count=Count('id')).order_by('date')
    
    # Entry type distribution
    type_distribution = entries.values('entry_type').annotate(count=Count('id'))
    
    # Form usage statistics
    form_usage = entries.values('form_definition__name').annotate(
        count=Count('id')
    ).exclude(form_definition__isnull=True)
    
    # Monthly trend (simplified for SQLite)
    monthly_trend = entries.extra({
        'month': "strftime('%Y-%m', created_at)"
    }).values('month').annotate(count=Count('id')).order_by('month')
    
    return Response({
        'success': True,
        'data': {
            'daily_trend': list(daily_counts),
            'type_distribution': list(type_distribution),
            'form_usage': list(form_usage),
            'monthly_trend': list(monthly_trend),
            'department': department.name if department else None
        }
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_form_definition(request):
    """Create a new dynamic form definition"""
    if request.user.role not in ['CHAIRMAN', 'DATA_MANAGER', 'HOD']:
        return Response({
            'success': False,
            'error': 'You do not have permission to create forms'
        }, status=status.HTTP_403_FORBIDDEN)
    
    # Validate department access
    department_id = request.data.get('department')
    if not department_id:
        return Response({
            'success': False,
            'error': 'Department is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    department = get_object_or_404(Department, id=department_id)
    
    # Check if HOD has access to this department
    if request.user.role == 'HOD' and request.user.department != department:
        return Response({
            'success': False,
            'error': 'You can only create forms for your own department'
        }, status=status.HTTP_403_FORBIDDEN)
    
    serializer = FormDefinitionSerializer(data=request.data)
    if serializer.is_valid():
        form = serializer.save(created_by=request.user)
        return Response({
            'success': True,
            'data': FormDefinitionSerializer(form).data,
            'message': 'Form created successfully'
        }, status=status.HTTP_201_CREATED)
    
    return Response({
        'success': False,
        'error': serializer.errors
    }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def form_builder_fields(request):
    """Get available field types for form builder"""
    field_types = [
        {
            'type': 'text',
            'label': 'Text Input',
            'description': 'Single line text input',
            'config_options': ['placeholder', 'max_length', 'required', 'default_value']
        },
        {
            'type': 'textarea',
            'label': 'Text Area',
            'description': 'Multi-line text input',
            'config_options': ['placeholder', 'rows', 'required', 'default_value']
        },
        {
            'type': 'number',
            'label': 'Number Input',
            'description': 'Numeric input field',
            'config_options': ['min', 'max', 'step', 'required', 'default_value']
        },
        {
            'type': 'select',
            'label': 'Dropdown Select',
            'description': 'Select from predefined options',
            'config_options': ['options', 'required', 'default_value', 'multiple']
        },
        {
            'type': 'checkbox',
            'label': 'Checkbox',
            'description': 'Boolean true/false input',
            'config_options': ['required', 'default_value']
        },
        {
            'type': 'date',
            'label': 'Date Picker',
            'description': 'Date selection input',
            'config_options': ['required', 'default_value', 'min_date', 'max_date']
        },
        {
            'type': 'datetime',
            'label': 'Date Time Picker',
            'description': 'Date and time selection input',
            'config_options': ['required', 'default_value']
        },
        {
            'type': 'email',
            'label': 'Email Input',
            'description': 'Email address input with validation',
            'config_options': ['placeholder', 'required', 'default_value']
        },
        {
            'type': 'file',
            'label': 'File Upload',
            'description': 'File attachment input',
            'config_options': ['accept', 'max_size', 'required']
        }
    ]
    
    validation_rules = [
        {'rule': 'required', 'description': 'Field is mandatory'},
        {'rule': 'numeric', 'description': 'Value must be numeric'},
        {'rule': 'min:X', 'description': 'Minimum value (replace X with number)'},
        {'rule': 'max:X', 'description': 'Maximum value (replace X with number)'},
        {'rule': 'in:option1,option2', 'description': 'Value must be in specified options'},
        {'rule': 'email', 'description': 'Value must be valid email'},
        {'rule': 'regex:pattern', 'description': 'Custom regular expression'}
    ]
    
    return Response({
        'success': True,
        'data': {
            'field_types': field_types,
            'validation_rules': validation_rules
        }
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_report(request):
    """Generate custom reports with filters"""
    user = request.user
    
    # Build base queryset
    if user.role in ['CHAIRMAN', 'DATA_MANAGER']:
        entries = DataEntry.objects.all()
    else:
        entries = DataEntry.objects.filter(department=user.department)
    
    # Apply filters from request
    filters = request.data.get('filters', {})
    
    if filters.get('date_range'):
        start_date = filters['date_range'].get('start')
        end_date = filters['date_range'].get('end')
        if start_date:
            entries = entries.filter(entry_date__gte=start_date)
        if end_date:
            entries = entries.filter(entry_date__lte=end_date)
    
    if filters.get('departments') and user.role in ['CHAIRMAN', 'DATA_MANAGER']:
        entries = entries.filter(department_id__in=filters['departments'])
    
    if filters.get('statuses'):
        entries = entries.filter(status__in=filters['statuses'])
    
    if filters.get('entry_types'):
        entries = entries.filter(entry_type__in=filters['entry_types'])
    
    # Apply search
    search_query = filters.get('search')
    if search_query:
        entries = entries.filter(
            Q(reference_number__icontains=search_query) |
            Q(data__icontains=search_query) |
            Q(entry_type__icontains=search_query)
        )
    
    # Get report configuration
    report_config = request.data.get('report_config', {})
    columns = report_config.get('columns', ['reference_number', 'entry_type', 'status', 'entry_date'])
    
    # Prepare data
    report_data = []
    for entry in entries.order_by('-created_at')[:1000]:  # Limit for performance
        row = {
            'id': str(entry.id),
            'reference_number': entry.reference_number,
            'department': entry.department.name,
            'entry_type': entry.entry_type,
            'status': entry.status,
            'entry_date': entry.entry_date.isoformat(),
            'created_by': entry.created_by.username,
            'created_at': entry.created_at.isoformat()
        }
        
        # Add dynamic data fields
        if isinstance(entry.data, dict):
            for key, value in entry.data.items():
                row[f'data_{key}'] = value
        
        # Only include requested columns
        filtered_row = {col: row.get(col) for col in columns if col in row}
        report_data.append(filtered_row)
    
    # Generate summary
    summary = {
        'total_entries': entries.count(),
        'date_range': {
            'start': entries.earliest('entry_date').entry_date if entries.exists() else None,
            'end': entries.latest('entry_date').entry_date if entries.exists() else None
        },
        'status_summary': list(entries.values('status').annotate(count=Count('id'))),
        'department_summary': list(entries.values('department__name').annotate(count=Count('id')))
    }
    
    return Response({
        'success': True,
        'data': {
            'report_data': report_data,
            'summary': summary,
            'metadata': {
                'generated_at': timezone.now().isoformat(),
                'generated_by': user.username,
                'total_records': len(report_data)
            }
        }
    })

# Add this to your existing views.py
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def bulk_create_entries(request):
    """Bulk create data entries from Excel-like data"""
    try:
        user = request.user
        entries_data = request.data.get('entries', [])
        
        if not entries_data:
            return Response({
                'success': False,
                'error': 'No entries provided'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        created_entries = []
        errors = []
        
        for index, entry_data in enumerate(entries_data):
            try:
                # Validate department access
                department_id = entry_data.get('department')
                if not department_id:
                    errors.append(f"Row {index + 1}: Department is required")
                    continue
                
                # Check department permissions
                if user.role not in ['CHAIRMAN', 'DATA_MANAGER'] and str(user.department.id) != str(department_id):
                    errors.append(f"Row {index + 1}: You don't have access to this department")
                    continue
                
                # Prepare data for serializer
                serializer_data = {
                    'department': department_id,
                    'data': entry_data.get('data', {}),
                    'entry_date': entry_data.get('entry_date', timezone.now().date()),
                    'entry_type': entry_data.get('entry_type', 'excel_import'),
                    'status': entry_data.get('status', 'DRAFT'),
                    'form_definition': entry_data.get('form_definition')
                }
                
                serializer = DataEntrySerializer(data=serializer_data)
                if serializer.is_valid():
                    entry = serializer.save(created_by=user)
                    created_entries.append(entry)
                else:
                    errors.append(f"Row {index + 1}: {serializer.errors}")
                    
            except Exception as e:
                errors.append(f"Row {index + 1}: {str(e)}")
        
        if errors and not created_entries:
            return Response({
                'success': False,
                'error': 'All entries failed validation',
                'details': errors
            }, status=status.HTTP_400_BAD_REQUEST)
        
        return Response({
            'success': True,
            'message': f'Successfully created {len(created_entries)} entries, {len(errors)} failed',
            'saved_count': len(created_entries),
            'failed_count': len(errors),
            'errors': errors if errors else None,
            'data': DataEntrySerializer(created_entries, many=True).data
        })
        
    except Exception as e:
        return Response({
            'success': False,
            'error': f'Server error: {str(e)}'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)