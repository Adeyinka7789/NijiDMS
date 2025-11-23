from django.core.management.base import BaseCommand
from apps.core.models import Department, User

class Command(BaseCommand):
    help = 'Seed initial data for NIJI DMS'

    def handle(self, *args, **options):
        # Create departments
        departments_data = [
            {'name': 'Engineering', 'slug': 'engineering', 'icon': 'fa-cogs', 'description': 'Farm Equipment Manufacturing'},
            {'name': 'Food Processing', 'slug': 'food-processing', 'icon': 'fa-utensils', 'description': 'Food Production & Processing'},
            {'name': 'Feedmill', 'slug': 'feedmill', 'icon': 'fa-seedling', 'description': 'Animal Feed Production'},
            {'name': 'Hotel', 'slug': 'hotel', 'icon': 'fa-hotel', 'description': 'Hospitality Services'},
            {'name': 'Laser Design', 'slug': 'laser-design', 'icon': 'fa-laser', 'description': 'Laser Cutting & Design'},
        ]

        for dept_data in departments_data:
            department, created = Department.objects.get_or_create(
                slug=dept_data['slug'],
                defaults=dept_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created department: {department.name}'))

        # Create test users
        engineering_dept = Department.objects.get(slug='engineering')
        
        users_data = [
            {'username': 'hod_eng', 'email': 'hod@nijigroup.com', 'role': 'HOD', 'department': engineering_dept},
            {'username': 'staff_eng', 'email': 'staff@nijigroup.com', 'role': 'STAFF', 'department': engineering_dept},
        ]

        for user_data in users_data:
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults={
                    'email': user_data['email'],
                    'role': user_data['role'],
                    'department': user_data['department'],
                    'first_name': user_data['username'].split('_')[0].title(),
                    'last_name': 'User',
                }
            )
            if created:
                user.set_password('test123')  # Set password
                user.save()
                self.stdout.write(self.style.SUCCESS(f'Created user: {user.username}'))

        self.stdout.write(self.style.SUCCESS('Successfully seeded initial data!'))