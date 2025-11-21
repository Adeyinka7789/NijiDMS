import os
import django
import requests
import json

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

# Login first
login_url = "http://localhost:8000/api/auth/login/"
login_data = {
    "username": "admin",
    "password": "admin123",
    "department": "engineering"
}

print("🔐 Logging in...")
response = requests.post(login_url, json=login_data)
if response.status_code != 200:
    print("❌ Login failed!")
    exit()

tokens = response.json()['tokens']
access_token = tokens['access']
print("✅ Login successful!")

headers = {
    "Authorization": f"Bearer {access_token}",
    "Content-Type": "application/json"
}

# Test endpoints
endpoints = [
    ("📊 Dashboard Stats", "/api/data/dashboard/stats/", "GET", None),
    ("📈 Department Analytics", "/api/data/analytics/department/", "GET", None),
    ("🔧 Form Builder Fields", "/api/data/forms/builder-fields/", "GET", None),
    ("📋 Report Generator", "/api/data/reports/generate/", "POST", {
        "filters": {},
        "report_config": {"columns": ["reference_number", "department", "status"]}
    })
]

base_url = "http://localhost:8000"

for name, endpoint, method, data in endpoints:
    print(f"\n{name}...")
    url = base_url + endpoint
    
    if method == "GET":
        response = requests.get(url, headers=headers)
    else:
        response = requests.post(url, json=data, headers=headers)
    
    if response.status_code == 200:
        print(f"✅ Success! Status: {response.status_code}")
        result = response.json()
        if result.get('success'):
            print(f"   Data keys: {list(result['data'].keys())}")
        else:
            print(f"   Error: {result.get('error')}")
    else:
        print(f"❌ Failed! Status: {response.status_code}")
        print(f"   Error: {response.text}")

print("\n🎉 Dashboard testing completed!")