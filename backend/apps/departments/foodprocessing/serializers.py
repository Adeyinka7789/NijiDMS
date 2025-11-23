from rest_framework import serializers
from .models import FoodProduct, ProductionBatch, QualityCheck, PackagingRecord, FoodProductionRecord

class FoodProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodProduct
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')

class ProductionBatchSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source='product.name', read_only=True)
    product_code = serializers.CharField(source='product.product_code', read_only=True)
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    
    class Meta:
        model = ProductionBatch
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')

class ProductionBatchCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductionBatch
        exclude = ('actual_quantity', 'status')

class QualityCheckSerializer(serializers.ModelSerializer):
    batch_number = serializers.CharField(source='batch.batch_number', read_only=True)
    product_name = serializers.CharField(source='batch.product.name', read_only=True)
    
    class Meta:
        model = QualityCheck
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')

class PackagingRecordSerializer(serializers.ModelSerializer):
    batch_number = serializers.CharField(source='batch.batch_number', read_only=True)
    product_name = serializers.CharField(source='batch.product.name', read_only=True)
    
    class Meta:
        model = PackagingRecord
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')

class FoodProductionRecordSerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.get_full_name', read_only=True)
    
    class Meta:
        model = FoodProductionRecord
        fields = [
            'id', 'date', 'week', 'month', 'tons_received', 'source', 'product',
            'peeling_quantity', 'weight_after_peeling', 'processing_date',
            'wet_weight', 'bags_produced', 'unit_of_measurement', 'comments',
            'yield_per_ton', 'status', 'created_at', 'created_by_name'
        ]
        read_only_fields = ['id', 'created_at', 'created_by_name']