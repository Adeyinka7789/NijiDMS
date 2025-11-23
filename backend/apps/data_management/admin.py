from django.contrib import admin
from .models import FormDefinition, DataEntry, Attachment, Comment

@admin.register(FormDefinition)
class FormDefinitionAdmin(admin.ModelAdmin):
    list_display = ('name', 'department', 'version', 'is_active', 'is_published', 'created_at')
    list_filter = ('department', 'is_active', 'is_published')
    search_fields = ('name', 'department__name')
    readonly_fields = ('created_at', 'updated_at')

@admin.register(DataEntry)
class DataEntryAdmin(admin.ModelAdmin):
    list_display = ('reference_number', 'department', 'entry_type', 'entry_date', 'status', 'created_by', 'created_at')
    list_filter = ('department', 'status', 'entry_type', 'entry_date')
    search_fields = ('reference_number', 'data')
    readonly_fields = ('created_at', 'updated_at', 'reference_number')

@admin.register(Attachment)
class AttachmentAdmin(admin.ModelAdmin):
    list_display = ('file_name', 'data_entry', 'file_size', 'mime_type', 'created_at')
    list_filter = ('mime_type',)
    search_fields = ('file_name', 'data_entry__reference_number')

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('data_entry', 'created_by', 'created_at', 'is_deleted')
    list_filter = ('is_deleted',)
    search_fields = ('content', 'data_entry__reference_number')
    readonly_fields = ('created_at', 'updated_at')