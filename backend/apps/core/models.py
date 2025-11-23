from django.db import models
import uuid
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.conf import settings

class UserManager(BaseUserManager):
    def create_user(self, username, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(username=username, email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'CHAIRMAN')
        return self.create_user(username, email, password, **extra_fields)

class BaseModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL,
                                   on_delete=models.SET_NULL, 
                                   null=True, blank=True, 
                                   related_name='created_%(class)s')
    
    class Meta:
        abstract = True

class Department(BaseModel):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True)
    color_theme = models.CharField(max_length=20, blank=True)
    is_active = models.BooleanField(default=True)
    security_key = models.CharField(max_length=255)  # Will be encrypted
    
    def __str__(self):
        return self.name

class User(AbstractBaseUser, BaseModel):
    ROLE_CHOICES = [
        ('CHAIRMAN', 'Chairman'),
        ('DATA_MANAGER', 'Data Manager'),
        ('HOD', 'Head of Department'),
        ('STAFF', 'Department Staff'),
        ('AUDITOR', 'External Auditor'),
    ]
    
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15, blank=True)
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    
    department = models.ForeignKey(Department, on_delete=models.CASCADE, null=True, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='STAFF')
    
    # Security fields
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    password_changed_at = models.DateTimeField(auto_now_add=True)
    failed_login_attempts = models.IntegerField(default=0)
    account_locked_until = models.DateTimeField(null=True, blank=True)
    
    # MFA
    mfa_enabled = models.BooleanField(default=False)
    mfa_secret = models.CharField(max_length=32, blank=True)
    
    date_joined = models.DateTimeField(auto_now_add=True)
    
    objects = UserManager()
    
    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email']
    
    def __str__(self):
        return f"{self.username} ({self.role})"
    
    def has_perm(self, perm, obj=None):
        return self.is_superuser
    
    def has_module_perms(self, app_label):
        return self.is_superuser
    
class SecurityConfig(BaseModel):
    """System-wide security configuration"""
    name = models.CharField(max_length=100, unique=True)
    value = models.TextField()
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'core_security_config'
    
    def __str__(self):
        return f"{self.name}: {self.value}"

class AuditLog(BaseModel):
    """Comprehensive audit logging"""
    ACTION_CHOICES = [
        ('CREATE', 'Create'),
        ('READ', 'Read'),
        ('UPDATE', 'Update'),
        ('DELETE', 'Delete'),
        ('LOGIN', 'Login'),
        ('LOGOUT', 'Logout'),
        ('EXPORT', 'Export'),
        ('APPROVE', 'Approve'),
        ('REJECT', 'Reject'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    resource_type = models.CharField(max_length=100)  # e.g., 'DataEntry', 'FormDefinition'
    resource_id = models.CharField(max_length=36, blank=True)  # UUID or other identifier
    description = models.TextField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    
    class Meta:
        db_table = 'core_audit_log'
        indexes = [
            models.Index(fields=['user', 'action']),
            models.Index(fields=['resource_type', 'resource_id']),
            models.Index(fields=['created_at']),
        ]
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user} {self.action} {self.resource_type} at {self.created_at}"

class DataAccessLog(BaseModel):
    """Log data access for sensitive information"""
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    data_entry = models.ForeignKey('data_management.DataEntry', on_delete=models.CASCADE)
    access_type = models.CharField(max_length=20, choices=[('VIEW', 'View'), ('EXPORT', 'Export'), ('MODIFY', 'Modify')])
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    accessed_fields = models.JSONField(default=list, blank=True)  # Which fields were accessed
    
    class Meta:
        db_table = 'core_data_access_log'
        indexes = [
            models.Index(fields=['user', 'data_entry']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.user} {self.access_type} {self.data_entry}"