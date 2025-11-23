from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from apps.core.views import root_view, homepage_view, login_view, dashboard_view

urlpatterns = [
    # Frontend views
    path('', homepage_view, name='homepage'),
    path('login/', login_view, name='login'),
    path('dashboard/', dashboard_view, name='dashboard'),
    
    # Admin
    path('admin/', admin.site.urls),
    
    # API Routes
    path('api/auth/', include('apps.authentication.urls')),
    path('api/food-processing/', include('apps.departments.foodprocessing.urls')),
    path('api/data/', include('apps.data_management.urls')),
    path('api/analytics/', include('apps.analytics.urls')),
    path('api/core/', include('apps.core.urls_security')),
    path('api/root/', root_view, name='api-root'),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)