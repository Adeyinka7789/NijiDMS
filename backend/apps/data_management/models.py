from django.db import models
from apps.core.models import BaseModel
import uuid

class FormDefinition(BaseModel):
    """Dynamic form definitions for each department"""
    department = models.ForeignKey('core.Department', on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    version = models.IntegerField(default=1)
    
    # JSON schema for form structure
    schema = models.JSONField()
    validation_rules = models.JSONField(blank=True, null=True)
    
    is_active = models.BooleanField(default=True)
    is_published = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ['department', 'name', 'version']
    
    def __str__(self):
        return f"{self.department.name} - {self.name} v{self.version}"

class DataEntry(BaseModel):
    """Generic data storage for all departments"""
    department = models.ForeignKey('core.Department', on_delete=models.CASCADE)
    form_definition = models.ForeignKey(FormDefinition, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Flexible data storage
    data = models.JSONField()
    entry_date = models.DateField()
    entry_type = models.CharField(max_length=50)
    reference_number = models.CharField(max_length=100, unique=True)
    
    # Workflow
    STATUS_CHOICES = [
        ('DRAFT', 'Draft'),
        ('SUBMITTED', 'Submitted'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected')
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='DRAFT')
    
    submitted_at = models.DateTimeField(null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey('core.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_entries')
    rejection_reason = models.TextField(blank=True)
    
    # Versioning
    version = models.IntegerField(default=1)
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='revisions')
    
    class Meta:
        indexes = [
            models.Index(fields=['department', 'entry_date']),
            models.Index(fields=['status']),
            models.Index(fields=['reference_number']),
        ]
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.reference_number} - {self.department.name}"

class Attachment(BaseModel):
    """File attachments for data entries"""
    data_entry = models.ForeignKey(DataEntry, on_delete=models.CASCADE, related_name='attachments')
    file_name = models.CharField(max_length=255)
    file_path = models.CharField(max_length=500)
    file_size = models.BigIntegerField()
    mime_type = models.CharField(max_length=100)
    
    def __str__(self):
        return self.file_name

class Comment(BaseModel):
    """Comments on data entries for collaboration"""
    data_entry = models.ForeignKey(DataEntry, on_delete=models.CASCADE, related_name='comments')
    parent_comment = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='replies')
    
    content = models.TextField()
    mentioned_users = models.ManyToManyField('core.User', blank=True, related_name='mentioned_in_comments')
    
    is_deleted = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['created_at']
    
    def __str__(self):
        return f"Comment by {self.created_by} on {self.data_entry}"