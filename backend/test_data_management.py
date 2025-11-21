import os
import django
import requests
from django.contrib.auth import get_user_model

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

User = get_user_model()

def test_data_management_apis():
    base_url = "http://localhost:8000/api"
    
    # Test data - adjust based on your actual users/departments
    test_data = {
        "username": "admin",  # or any user you have
        "password": "admin123"
    }
    
    # 1. Login to get token
    print("🔐 Testing login...")
    login_response = requests.post(f"{base_url}/auth/login/", data=test_data)
    
    if login_response.status_code != 200:
        print("❌ Login failed. Please create a user first.")
        return
    
    token = login_response.json().get('access')
    headers = {'Authorization': f'Bearer {token}'}
    print("✅ Login successful!")
    
    # 2. Test form definitions endpoint
    print("\n📋 Testing form definitions...")
    forms_response = requests.get(f"{base_url}/data/forms/", headers=headers)
    print(f"Forms status: {forms_response.status_code}")
    if forms_response.status_code == 200:
        print(f"Forms data: {forms_response.json()}")
    
    # 3. Test data entries list
    print("\n📊 Testing data entries list...")
    entries_response = requests.get(f"{base_url}/data/data-entries/", headers=headers)
    print(f"Entries status: {entries_response.status_code}")
    if entries_response.status_code == 200:
        entries_data = entries_response.json()
        print(f"Total entries: {entries_data.get('total_count', 0)}")
    
    # 4. Test creating a new data entry
    print("\n➕ Testing data entry creation...")
    new_entry_data = {
        "department": "1",  # Replace with actual department ID
        "entry_type": "PRODUCTION_RECORD",
        "entry_date": "2024-01-15",
        "data": {
            "product_name": "Test Product",
            "quantity": 100,
            "batch_number": "BATCH-001",
            "quality_check": "PASS"
        }
    }
    
    create_response = requests.post(f"{base_url}/data/data-entries/", 
                                   json=new_entry_data, headers=headers)
    print(f"Create entry status: {create_response.status_code}")
    if create_response.status_code == 201:
        created_entry = create_response.json()
        print(f"✅ Entry created: {created_entry['data']['reference_number']}")
        entry_id = created_entry['data']['id']
        
        # 5. Test getting the specific entry
        print(f"\n🔍 Testing get entry {entry_id}...")
        get_response = requests.get(f"{base_url}/data/data-entries/{entry_id}/", headers=headers)
        print(f"Get entry status: {get_response.status_code}")
        
        # 6. Test submission for approval
        print(f"\n📤 Testing submission for approval...")
        submit_response = requests.post(f"{base_url}/data/data-entries/{entry_id}/submit/", headers=headers)
        print(f"Submit status: {submit_response.status_code}")
        if submit_response.status_code == 200:
            print("✅ Entry submitted for approval!")
    
    print("\n🎉 Data management API testing completed!")

if __name__ == "__main__":
    test_data_management_apis()