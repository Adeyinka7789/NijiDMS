from django.contrib import admin
from .models import User, Department

# Simple User Admin
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'department', 'is_active')
    list_filter = ('role', 'department', 'is_active')
    search_fields = ('username', 'first_name', 'last_name', 'email')
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'email', 'phone')}),
        ('NIJI DMS Info', {'fields': ('role', 'department')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser')}),
        # FIX: Removed 'date_joined' from the fields list, as it is non-editable.
        ('Important dates', {'fields': ('last_login',)}), 
    )

# Department Admin
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}

# Register models
admin.site.register(User, UserAdmin)
admin.site.register(Department, DepartmentAdmin)