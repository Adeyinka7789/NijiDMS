from rest_framework import serializers
from apps.core.models import User, Department
from django.contrib.auth import authenticate as django_authenticate

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()
    department = serializers.CharField(required=False, allow_blank=True)  # Make it optional
    
    def validate(self, data):
        username = data.get('username')
        password = data.get('password')
        department_slug = data.get('department')
        
        # Authenticate user using Django's authenticate
        user = django_authenticate(username=username, password=password)
        if not user:
            raise serializers.ValidationError("Invalid credentials")
        
        if not user.is_active:
            raise serializers.ValidationError("Account is disabled")
        
        # If department is provided, validate access
        if department_slug:
            try:
                department = Department.objects.get(slug=department_slug, is_active=True)
            except Department.DoesNotExist:
                raise serializers.ValidationError("Invalid department")
            
            # Check if user has access to this department
            if user.role not in ['CHAIRMAN', 'DATA_MANAGER'] and user.department != department:
                raise serializers.ValidationError("You don't have access to this department")
            
            data['department'] = department
        else:
            # If no department specified, use user's default department
            data['department'] = user.department
        
        data['user'] = user
        return data

class UserSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source='department.name', read_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'role', 'department', 'department_name']