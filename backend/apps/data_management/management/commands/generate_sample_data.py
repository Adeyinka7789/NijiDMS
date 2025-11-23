from django.core.management.base import BaseCommand
from django.utils import timezone
from data_management.models import DataEntry, FormDefinition
from apps.core.models import Department, User
import random
from datetime import timedelta

class Command(BaseCommand):
    help = 'Generate sample data for testing'
    
    def handle(self, *args, **options):
        # Get or create test user
        user, _ = User.objects.get_or_create(
            username='test_user',
            defaults={
                'email': 'test@niji.com',
                'first_name': 'Test',
                'last_name': 'User'
            }
        )
        
        departments = Department.objects.all()
        form_definitions = FormDefinition.objects.filter(is_active=True)
        
        if not form_definitions.exists():
            self.stdout.write(self.style.ERROR('No form definitions found. Please create forms first.'))
            return
        
        # Generate sample data entries
        entry_types = ['DAILY_REPORT', 'PRODUCTION_RECORD', 'QUALITY_CHECK', 'OPERATIONS_LOG']
        
        for i in range(50):  # Create 50 sample entries
            department = random.choice(departments)
            form_definition = random.choice([fd for fd in form_definitions if fd.department == department] or [None])
            entry_date = timezone.now().date() - timedelta(days=random.randint(0, 30))
            
            # Generate sample data based on form schema
            sample_data = {}
            if form_definition and form_definition.schema:
                for field in form_definition.schema.get('fields', []):
                    field_name = field.get('name')
                    field_type = field.get('type')
                    
                    if field_type == 'number':
                        sample_data[field_name] = random.randint(1, 1000)
                    elif field_type == 'text':
                        sample_data[field_name] = f"Sample {field_name} {i+1}"
                    elif field_type == 'select':
                        options = field.get('options', ['OPTION1', 'OPTION2'])
                        sample_data[field_name] = random.choice(options)
                    elif field_type == 'textarea':
                        sample_data[field_name] = f"Sample notes for {field_name} in entry {i+1}"
            
            DataEntry.objects.create(
                department=department,
                form_definition=form_definition,
                data=sample_data,
                entry_date=entry_date,
                entry_type=random.choice(entry_types),
                status=random.choice(['DRAFT', 'SUBMITTED', 'APPROVED']),
                created_by=user
            )
        
        self.stdout.write(self.style.SUCCESS('Successfully generated 50 sample data entries'))