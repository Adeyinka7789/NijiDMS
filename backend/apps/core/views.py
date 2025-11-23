from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render

@csrf_exempt
def root_view(request):
    return JsonResponse({
        'message': 'NIJI Data Management System API',
        'version': '1.0.0',
        'endpoints': {
            'admin': '/admin/',
            'authentication': '/api/auth/',
            'login': '/api/auth/login/',
            'current_user': '/api/auth/me/',
            'logout': '/api/auth/logout/'
        }
    })

def homepage_view(request):
    return render(request, 'index.html')

def login_view(request):
    department_slug = request.GET.get('dept', '')
    return render(request, 'login.html', {'department_slug': department_slug})

def dashboard_view(request):
    return render(request, 'dashboard.html')