from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from .models import LoginAttempt
from apps.core.models import User, Department
from .serializers import UserSerializer

@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
    
    if not serializer.is_valid():
        # Log failed attempt
        LoginAttempt.objects.create(
            username=request.data.get('username', ''),
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            success=False,
            failure_reason=str(serializer.errors),
            department_slug=request.data.get('department', '')
        )
        return Response({
            'success': False,
            'error': {
                'code': 'VALIDATION_ERROR',
                'message': 'Invalid input data',
                'details': serializer.errors
            }
        }, status=status.HTTP_400_BAD_REQUEST)
    
    username = serializer.validated_data['username']
    password = serializer.validated_data['password']
    department_slug = serializer.validated_data['department']
    
    # Authenticate user
    user = authenticate(username=username, password=password)
    
    if user is None or not user.is_active:
        LoginAttempt.objects.create(
            username=username,
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            success=False,
            failure_reason='Invalid credentials or inactive account',
            department_slug=department_slug
        )
        return Response({
            'success': False,
            'error': {
                'code': 'INVALID_CREDENTIALS',
                'message': 'Invalid username or password'
            }
        }, status=status.HTTP_401_UNAUTHORIZED)
    
    # Check department access
    try:
        department = Department.objects.get(slug=department_slug, is_active=True)
    except Department.DoesNotExist:
        LoginAttempt.objects.create(
            username=username,
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            success=False,
            failure_reason='Invalid department',
            department_slug=department_slug
        )
        return Response({
            'success': False,
            'error': {
                'code': 'INVALID_DEPARTMENT',
                'message': 'Invalid department'
            }
        }, status=status.HTTP_400_BAD_REQUEST)
    
    # Check if user has access to this department
    if user.role not in ['CHAIRMAN', 'DATA_MANAGER'] and user.department != department:
        LoginAttempt.objects.create(
            username=username,
            ip_address=get_client_ip(request),
            user_agent=request.META.get('HTTP_USER_AGENT', ''),
            success=False,
            failure_reason='No access to department',
            department_slug=department_slug
        )
        return Response({
            'success': False,
            'error': {
                'code': 'ACCESS_DENIED',
                'message': 'You do not have access to this department'
            }
        }, status=status.HTTP_403_FORBIDDEN)
    
    # Successful login
    LoginAttempt.objects.create(
        username=username,
        ip_address=get_client_ip(request),
        user_agent=request.META.get('HTTP_USER_AGENT', ''),
        success=True,
        department_slug=department_slug
    )
    
    # Generate JWT tokens
    refresh = RefreshToken.for_user(user)
    access_token = str(refresh.access_token)
    
    # Return user data with JWT tokens
    user_data = UserSerializer(user).data
    return Response({
        'success': True,
        'data': user_data,
        'tokens': {
            'access': access_token,
            'refresh': str(refresh)
        },
        'message': 'Login successful'
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    # With JWT, logout is handled on the client side by discarding the token
    return Response({
        'success': True,
        'message': 'Logout successful'
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def current_user_view(request):
    user = request.user
    user_data = UserSerializer(user).data
    return Response({
        'success': True,
        'data': user_data
    })

@api_view(['POST'])
@permission_classes([AllowAny])
def refresh_token_view(request):
    """Refresh JWT token"""
    refresh_token = request.data.get('refresh')
    
    if not refresh_token:
        return Response({
            'success': False,
            'error': 'Refresh token is required'
        }, status=status.HTTP_400_BAD_REQUEST)
    
    try:
        refresh = RefreshToken(refresh_token)
        access_token = str(refresh.access_token)
        
        return Response({
            'success': True,
            'access': access_token
        })
    except Exception as e:
        return Response({
            'success': False,
            'error': 'Invalid refresh token'
        }, status=status.HTTP_401_UNAUTHORIZED)

# Serializer for login
class LoginSerializer:
    def __init__(self, data):
        self.data = data
        self.errors = {}
    
    def is_valid(self):
        username = self.data.get('username')
        password = self.data.get('password')
        department = self.data.get('department')
        
        if not username:
            self.errors['username'] = ['This field is required.']
        if not password:
            self.errors['password'] = ['This field is required.']
        if not department:
            self.errors['department'] = ['This field is required.']
        
        return len(self.errors) == 0
    
    @property
    def validated_data(self):
        return {
            'username': self.data.get('username'),
            'password': self.data.get('password'),
            'department': self.data.get('department')
        }

def get_client_ip(request):
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip