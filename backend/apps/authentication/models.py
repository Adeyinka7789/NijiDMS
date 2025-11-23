from django.db import models
from apps.core.models import BaseModel, User

class LoginAttempt(BaseModel):
    username = models.CharField(max_length=150)
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    success = models.BooleanField(default=False)
    failure_reason = models.CharField(max_length=100, blank=True)
    department_slug = models.CharField(max_length=100, blank=True)
    
    # Device fingerprinting
    device_id = models.CharField(max_length=255, blank=True)
    geolocation = models.JSONField(null=True, blank=True)

    def __str__(self):
        return f"{self.username} - {'Success' if self.success else 'Failed'}"

class UserSession(BaseModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    token = models.CharField(max_length=255, unique=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    device_id = models.CharField(max_length=255, blank=True)
    last_activity = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField()
    
    def is_expired(self):
        from django.utils import timezone
        return timezone.now() > self.expires_at

    def __str__(self):
        return f"{self.user.username} - {self.expires_at}"