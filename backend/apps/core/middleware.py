import json
from django.utils import timezone
from .models import AuditLog

class AuditMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Skip logging for certain paths
        excluded_paths = ['/admin/', '/static/', '/media/', '/health/']
        if any(request.path.startswith(path) for path in excluded_paths):
            return self.get_response(request)
        
        # Process request
        response = self.get_response(request)
        
        # Log significant actions
        if request.user.is_authenticated:
            self.log_request(request, response)
        
        return response
    
    def log_request(self, request, response):
        try:
            action = self.determine_action(request, response)
            if action:
                AuditLog.objects.create(
                    user=request.user,
                    action=action,
                    resource_type=self.get_resource_type(request),
                    resource_id=self.get_resource_id(request),
                    description=self.get_description(request, response),
                    ip_address=self.get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                    metadata=self.get_metadata(request, response)
                )
        except Exception as e:
            # Don't break the request if logging fails
            print(f"Audit logging failed: {e}")
    
    def determine_action(self, request, response):
        method = request.method
        if method == 'POST':
            return 'CREATE'
        elif method == 'GET':
            return 'READ'
        elif method == 'PUT' or method == 'PATCH':
            return 'UPDATE'
        elif method == 'DELETE':
            return 'DELETE'
        return None
    
    def get_resource_type(self, request):
        # Extract resource type from URL
        path_parts = request.path.split('/')
        if len(path_parts) > 2:
            return path_parts[2].title()  # e.g., 'data-entries' -> 'DataEntries'
        return 'Unknown'
    
    def get_resource_id(self, request):
        # Extract resource ID from URL
        path_parts = request.path.split('/')
        if len(path_parts) > 3 and path_parts[3].isalnum():
            return path_parts[3]
        return ''
    
    def get_description(self, request, response):
        return f"{request.method} {request.path} - Status: {response.status_code}"
    
    def get_client_ip(self, request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def get_metadata(self, request, response):
        return {
            'path': request.path,
            'method': request.method,
            'status_code': response.status_code,
            'content_type': response.get('Content-Type', ''),
        }