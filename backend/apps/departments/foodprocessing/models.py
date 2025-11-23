from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class FoodProduct(models.Model):
    """Food product catalog"""
    name = models.CharField(max_length=200)
    product_code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True)
    unit_of_measure = models.CharField(max_length=50, default='kg')
    shelf_life_days = models.IntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'food_processing_products'
        verbose_name = 'Food Product'
        verbose_name_plural = 'Food Products'

    def __str__(self):
        return f"{self.name} ({self.product_code})"

class ProductionBatch(models.Model):
    """Food production batch records"""
    BATCH_STATUS = [
        ('draft', 'Draft'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('quality_check', 'Quality Check'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    batch_number = models.CharField(max_length=100, unique=True)
    product = models.ForeignKey(FoodProduct, on_delete=models.PROTECT)
    planned_quantity = models.DecimalField(max_digits=10, decimal_places=2)
    actual_quantity = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    production_date = models.DateField()
    shift = models.CharField(max_length=20, choices=[
        ('morning', 'Morning Shift'),
        ('afternoon', 'Afternoon Shift'),
        ('night', 'Night Shift')
    ])
    status = models.CharField(max_length=20, choices=BATCH_STATUS, default='draft')
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)
    supervisor = models.CharField(max_length=100)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.PROTECT, related_name='food_batches')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'food_processing_batches'
        verbose_name = 'Production Batch'
        verbose_name_plural = 'Production Batches'
        ordering = ['-production_date', '-created_at']

    def __str__(self):
        return f"{self.batch_number} - {self.product.name}"

class QualityCheck(models.Model):
    """Quality control checks for food products"""
    batch = models.ForeignKey(ProductionBatch, on_delete=models.CASCADE, related_name='quality_checks')
    check_type = models.CharField(max_length=100, choices=[
        ('raw_material', 'Raw Material Check'),
        ('in_process', 'In-Process Check'),
        ('final_product', 'Final Product Check')
    ])
    checked_by = models.CharField(max_length=100)
    check_date = models.DateTimeField()
    parameters = models.JSONField(default=dict)  # Store various quality parameters
    passed = models.BooleanField(default=False)
    comments = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'food_processing_quality_checks'
        verbose_name = 'Quality Check'
        verbose_name_plural = 'Quality Checks'

class PackagingRecord(models.Model):
    """Packaging and labeling records"""
    batch = models.ForeignKey(ProductionBatch, on_delete=models.CASCADE, related_name='packaging')
    package_type = models.CharField(max_length=100)
    package_size = models.CharField(max_length=50)
    units_packaged = models.IntegerField()
    packaging_date = models.DateTimeField()
    operator = models.CharField(max_length=100)
    lot_number = models.CharField(max_length=100)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'food_processing_packaging'
        verbose_name = 'Packaging Record'
        verbose_name_plural = 'Packaging Records'

class FoodProductionRecord(models.Model):
    """Food production records matching Excel structure"""
    PRODUCT_CHOICES = [
        ('Fufu', 'Fufu'),
        ('Flour', 'Flour'),
        ('Garri', 'Garri'),
    ]
    
    MONTH_CHOICES = [
        ('January', 'January'),
        ('February', 'February'),
        ('March', 'March'),
        ('April', 'April'),
        ('May', 'May'),
        ('June', 'June'),
        ('July', 'July'),
        ('August', 'August'),
        ('September', 'September'),
        ('October', 'October'),
        ('November', 'November'),
        ('December', 'December'),
    ]
    
    # Core tracking
    date = models.DateField()                    # DATE
    week = models.IntegerField()                 # WEEK  
    month = models.CharField(
        max_length=20, 
        choices=MONTH_CHOICES,                   # MONTH as dropdown
        default='January'
    )      
    
    # Raw material intake
    tons_received = models.DecimalField(max_digits=8, decimal_places=2)  # TONS_RECEIVED
    source = models.CharField(max_length=100, blank=True, null=True)     # SOURCE
    
    # Product info
    product = models.CharField(max_length=50, choices=PRODUCT_CHOICES)   # PRODUCT
    
    # Processing stages
    peeling_quantity = models.DecimalField(max_digits=8, decimal_places=2)    # PEELING_QUANTITY
    weight_after_peeling = models.DecimalField(max_digits=8, decimal_places=2) # WEIGHT_AFTER_PEELING
    processing_date = models.DateField()                                      # PROCESSING_DATE
    wet_weight = models.DecimalField(max_digits=8, decimal_places=2)          # WET_WEIGHT
    
    # Final output
    bags_produced = models.DecimalField(max_digits=8, decimal_places=2)       # BAGS_PRODUCED
    unit_of_measurement = models.CharField(max_length=20, default='50kg')     # UNIT_OF_MEASUREMENT
    
    # Quality & comments
    comments = models.TextField(blank=True)                                   # COMMENTS
    yield_per_ton = models.DecimalField(max_digits=6, decimal_places=1)       # YIELD PER TON(2)
    
    # System fields
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    status = models.CharField(max_length=20, default='DRAFT')
    created_by = models.ForeignKey(User, on_delete=models.PROTECT)
    
    class Meta:
        db_table = 'food_processing_records'
        ordering = ['-date', '-processing_date']
        verbose_name = 'Food Production Record'
        verbose_name_plural = 'Food Production Records'

    # CALCULATED PROPERTIES
    @property
    def tons_in_kg(self):
        """Tons in Kg = Tons * 1000"""
        if self.tons_received:
            return self.tons_received * 1000
        return 0

    @property
    def real_conversion_ratio(self):
        """Real Conversion ratio = Tons received in Kg / Bags produced"""
        if self.bags_produced and self.bags_produced > 0:
            return self.tons_in_kg / self.bags_produced
        return 0

    @property
    def waste_in_tons(self):
        """Waste in tons = Peeling quantity / 1000"""
        if self.peeling_quantity:
            return self.peeling_quantity / 1000
        return 0

    @property
    def waste_percentage(self):
        """Waste percentage = waste in tons * 0.25"""
        return self.waste_in_tons * 0.25

    @property
    def expected_weight_after_peeling(self):
        """Expected weight after peeling = Tons received - Waste in tons"""
        if self.tons_received:
            return self.tons_received - self.waste_in_tons
        return 0

    @property
    def expected_bags(self):
        """Calculate expected bags based on product type"""
        if not self.tons_received:
            return 0
            
        if self.product == 'Fufu':
            # Fufu Expected Bags = Tons * 0.2 * 1000 / 50
            return self.tons_received * 0.2 * 1000 / 50
        else:
            # Garri and Flour expected bags = Tons * 0.25 * 1000 / 50
            return self.tons_received * 0.25 * 1000 / 50

    def save(self, *args, **kwargs):
        """Auto-calculate yield_per_ton before saving"""
        # Calculate yield per ton = Bags produced / Tons received
        if self.tons_received and self.tons_received > 0 and self.bags_produced:
            self.yield_per_ton = self.bags_produced / self.tons_received
        
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.date} - {self.product} - {self.tons_received} tons"