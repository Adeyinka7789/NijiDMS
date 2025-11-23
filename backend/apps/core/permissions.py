from rest_framework import permissions
from .models import Department

class IsChairman(permissions.BasePermission):
    """Allow access only to Chairman users."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'CHAIRMAN')

class IsDataManager(permissions.BasePermission):
    """Allow access only to Data Manager users."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'DATA_MANAGER')

class IsHOD(permissions.BasePermission):
    """Allow access only to Head of Department users."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'HOD')

class IsStaff(permissions.BasePermission):
    """Allow access only to Staff users."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'STAFF')

class HasDepartmentAccess(permissions.BasePermission):
    """Check if user has access to specific department data."""
    def has_object_permission(self, request, view, obj):
        user = request.user
        
        # Chairman and Data Manager can access all departments
        if user.role in ['CHAIRMAN', 'DATA_MANAGER']:
            return True
        
        # HOD and Staff can only access their own department
        if hasattr(obj, 'department'):
            return obj.department == user.department
        elif hasattr(obj, 'departments'):
            # For objects that have multiple departments
            return user.department in obj.departments.all()
        
        return False

class CanEditFormDefinition(permissions.BasePermission):
    """Check if user can edit form definitions."""
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user.role in ['CHAIRMAN', 'DATA_MANAGER', 'HOD']
    
    def has_object_permission(self, request, view, obj):
        user = request.user
        
        if request.method in permissions.SAFE_METHODS:
            return True
            
        # Chairman and Data Manager can edit all forms
        if user.role in ['CHAIRMAN', 'DATA_MANAGER']:
            return True
            
        # HOD can only edit forms in their department
        if user.role == 'HOD':
            return obj.department == user.department
            
        return False

class CanApproveEntries(permissions.BasePermission):
    """Check if user can approve data entries."""
    def has_permission(self, request, view):
        return request.user.role in ['CHAIRMAN', 'DATA_MANAGER', 'HOD']
    
    def has_object_permission(self, request, view, obj):
        user = request.user
        
        # Chairman and Data Manager can approve any entry
        if user.role in ['CHAIRMAN', 'DATA_MANAGER']:
            return True
            
        # HOD can only approve entries in their department
        if user.role == 'HOD':
            return obj.department == user.department
            
        return False