import os
import django
from data_management.models import FormDefinition
from core.models import Department

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

def create_sample_forms():
    # Get departments (create if they don't exist)
    engineering, _ = Department.objects.get_or_create(
        name="Engineering",
        defaults={'description': 'Engineering Department'}
    )
    
    foods, _ = Department.objects.get_or_create(
        name="Foods",
        defaults={'description': 'Foods Department'}
    )
    
    farms, _ = Department.objects.get_or_create(
        name="Farms", 
        defaults={'description': 'Farms Department'}
    )
    
    # Engineering Production Form
    engineering_form = FormDefinition.objects.create(
        department=engineering,
        name="Daily Production Report",
        description="Daily production metrics and issues",
        schema={
            "fields": [
                {
                    "name": "machine_utilization",
                    "label": "Machine Utilization (%)",
                    "type": "number",
                    "required": True,
                    "min": 0,
                    "max": 100
                },
                {
                    "name": "units_produced", 
                    "label": "Units Produced",
                    "type": "number",
                    "required": True,
                    "min": 0
                },
                {
                    "name": "downtime_hours",
                    "label": "Downtime (Hours)",
                    "type": "number",
                    "required": True,
                    "min": 0
                },
                {
                    "name": "quality_issues",
                    "label": "Quality Issues",
                    "type": "textarea",
                    "required": False
                }
            ]
        },
        validation_rules={
            "machine_utilization": "required|numeric|min:0|max:100",
            "units_produced": "required|numeric|min:0",
            "downtime_hours": "required|numeric|min:0"
        },
        is_active=True,
        is_published=True
    )
    
    # Foods Quality Control Form
    foods_form = FormDefinition.objects.create(
        department=foods,
        name="Quality Control Checklist",
        description="Daily quality control inspections",
        schema={
            "fields": [
                {
                    "name": "product_batch",
                    "label": "Product Batch Number",
                    "type": "text",
                    "required": True
                },
                {
                    "name": "temperature_check",
                    "label": "Storage Temperature (°C)",
                    "type": "number",
                    "required": True
                },
                {
                    "name": "ph_level",
                    "label": "pH Level",
                    "type": "number",
                    "required": True,
                    "step": 0.1
                },
                {
                    "name": "visual_inspection",
                    "label": "Visual Inspection Result",
                    "type": "select",
                    "options": ["PASS", "FAIL", "REWORK"],
                    "required": True
                },
                {
                    "name": "inspector_notes",
                    "label": "Inspector Notes",
                    "type": "textarea",
                    "required": False
                }
            ]
        },
        validation_rules={
            "product_batch": "required",
            "temperature_check": "required|numeric|min:-50|max:100",
            "ph_level": "required|numeric|min:0|max:14",
            "visual_inspection": "required|in:PASS,FAIL,REWORK"
        },
        is_active=True,
        is_published=True
    )
    
    # Farms Daily Operations Form
    farms_form = FormDefinition.objects.create(
        department=farms,
        name="Farm Daily Operations",
        description="Daily farm activities and metrics",
        schema={
            "fields": [
                {
                    "name": "animals_fed",
                    "label": "Animals Fed",
                    "type": "number",
                    "required": True,
                    "min": 0
                },
                {
                    "name": "feed_consumption_kg",
                    "label": "Feed Consumption (kg)",
                    "type": "number",
                    "required": True,
                    "min": 0,
                    "step": 0.1
                },
                {
                    "name": "water_consumption_liters", 
                    "label": "Water Consumption (Liters)",
                    "type": "number",
                    "required": True,
                    "min": 0
                },
                {
                    "name": "health_issues",
                    "label": "Health Issues Observed",
                    "type": "textarea",
                    "required": False
                },
                {
                    "name": "weather_conditions",
                    "label": "Weather Conditions",
                    "type": "select", 
                    "options": ["SUNNY", "CLOUDY", "RAINY", "STORMY"],
                    "required": True
                }
            ]
        },
        validation_rules={
            "animals_fed": "required|numeric|min:0",
            "feed_consumption_kg": "required|numeric|min:0",
            "water_consumption_liters": "required|numeric|min:0",
            "weather_conditions": "required|in:SUNNY,CLOUDY,RAINY,STORMY"
        },
        is_active=True, 
        is_published=True
    )
    
    print("✅ Sample forms created successfully!")
    print(f"   - Engineering: {engineering_form.name}")
    print(f"   - Foods: {foods_form.name}") 
    print(f"   - Farms: {farms_form.name}")

if __name__ == "__main__":
    create_sample_forms()