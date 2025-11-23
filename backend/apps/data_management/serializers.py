from rest_framework import serializers
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import FormDefinition, DataEntry, Attachment, Comment
from apps.core.serializers import UserSerializer

class FormDefinitionSerializer(serializers.ModelSerializer):
    class Meta:
        model = FormDefinition
        fields = ['id', 'name', 'description', 'version', 'schema', 'validation_rules', 'is_active', 'is_published']

class AttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attachment
        fields = ['id', 'file_name', 'file_path', 'file_size', 'mime_type', 'created_at']

class CommentSerializer(serializers.ModelSerializer):
    created_by_details = UserSerializer(source='created_by', read_only=True)
    
    class Meta:
        model = Comment
        fields = ['id', 'content', 'created_by', 'created_by_details', 'created_at', 'is_deleted']

class DataEntrySerializer(serializers.ModelSerializer):
    attachments = AttachmentSerializer(many=True, read_only=True)
    comments = CommentSerializer(many=True, read_only=True)
    created_by_details = UserSerializer(source='created_by', read_only=True)
    approved_by_details = UserSerializer(source='approved_by', read_only=True)
    
    class Meta:
        model = DataEntry
        fields = [
            'id', 'reference_number', 'department', 'form_definition', 'data', 
            'entry_date', 'entry_type', 'status', 'submitted_at', 'approved_at',
            'approved_by', 'approved_by_details', 'rejection_reason', 'version',
            'attachments', 'comments', 'created_by', 'created_by_details',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['reference_number', 'created_by', 'created_at', 'updated_at']
    
    def validate_data(self, value):
        """Validate data against form definition schema"""
        form_definition = None
        
        # Get form_definition from context or instance
        if hasattr(self, 'initial_data') and 'form_definition' in self.initial_data:
            try:
                form_definition = FormDefinition.objects.get(id=self.initial_data['form_definition'])
            except FormDefinition.DoesNotExist:
                pass
        elif self.instance and self.instance.form_definition:
            form_definition = self.instance.form_definition
        
        if not form_definition:
            return value  # No validation without form definition
        
        # Get validation rules from form definition
        validation_rules = form_definition.validation_rules or {}
        
        for field_name, rules in validation_rules.items():
            if isinstance(rules, str):
                rules_list = rules.split('|')
            else:
                rules_list = rules
            
            if 'required' in rules_list and field_name not in value:
                raise serializers.ValidationError(f"Field '{field_name}' is required")
            
            if field_name not in value:
                continue
                
            field_value = value[field_name]
            
            # Apply validation rules
            if 'numeric' in rules_list and not isinstance(field_value, (int, float)):
                raise serializers.ValidationError(f"Field '{field_name}' must be numeric")
            
            # Extract min/max values from rules
            for rule in rules_list:
                if rule.startswith('min:'):
                    min_val = float(rule.split(':')[1])
                    if field_value < min_val:
                        raise serializers.ValidationError(f"Field '{field_name}' must be at least {min_val}")
                
                if rule.startswith('max:'):
                    max_val = float(rule.split(':')[1])
                    if field_value > max_val:
                        raise serializers.ValidationError(f"Field '{field_name}' must be at most {max_val}")
                
                if rule.startswith('in:'):
                    allowed_values = rule.split(':')[1].split(',')
                    if field_value not in allowed_values:
                        raise serializers.ValidationError(f"Field '{field_name}' must be one of: {', '.join(allowed_values)}")
        
        return value
    
    def validate(self, data):
        """Additional business logic validation"""
        # Ensure entry date is not in the future
        entry_date = data.get('entry_date')
        if entry_date and entry_date > timezone.now().date():
            raise serializers.ValidationError("Entry date cannot be in the future")
        
        # Ensure only draft/submitted entries can be modified
        if self.instance and self.instance.status not in ['DRAFT', 'SUBMITTED']:
            raise serializers.ValidationError("Only draft or submitted entries can be modified")
        
        return data
    
    def create(self, validated_data):
        # Generate reference number
        department = validated_data['department']
        entry_type = validated_data['entry_type']
        count = DataEntry.objects.filter(department=department, entry_type=entry_type).count() + 1
        validated_data['reference_number'] = f"{department.code.upper() if hasattr(department, 'code') else 'DEPT'}-{entry_type.upper()}-{count:05d}"
        
        return super().create(validated_data)