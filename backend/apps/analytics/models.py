from django.db import models
from apps.core.models import BaseModel

class KPIDefinition(BaseModel):
    """KPI definitions for each department"""
    department = models.ForeignKey('core.Department', on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    calculation_formula = models.TextField()
    unit = models.CharField(max_length=50)
    
    # Thresholds
    target_value = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    warning_threshold = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    critical_threshold = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    
    # Display
    chart_type = models.CharField(max_length=50, blank=True)
    color_scheme = models.CharField(max_length=50, blank=True)
    
    is_active = models.BooleanField(default=True)

class KPIValue(BaseModel):
    """Time-series KPI values"""
    kpi_definition = models.ForeignKey(KPIDefinition, on_delete=models.CASCADE)
    value = models.DecimalField(max_digits=15, decimal_places=2)
    date = models.DateField()
    calculated_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['kpi_definition', 'date']

class Dashboard(BaseModel):
    """User dashboard configurations"""
    department = models.ForeignKey('core.Department', on_delete=models.CASCADE, null=True, blank=True)
    user = models.ForeignKey('core.User', on_delete=models.CASCADE, null=True, blank=True)
    
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    # Layout configuration
    layout = models.JSONField()
    default_filters = models.JSONField(blank=True, null=True)
    
    is_default = models.BooleanField(default=False)
    is_shared = models.BooleanField(default=False)