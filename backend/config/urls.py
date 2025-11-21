from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from core.views import root_view, homepage_view, login_view, dashboard_view

urlpatterns = [
    path('', homepage_view, name='homepage'),
    path('login/', login_view, name='login'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('admin/', admin.site.urls),
    path('api/auth/', include('authentication.urls')),
    path('api/', include('departments.urls')),
    path('api/root/', root_view, name='api-root'),
    path('api/data/', include('data_management.urls')),
    path('api/core/', include('core.urls_security')),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)