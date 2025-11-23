from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter

from .models import FoodProduct, ProductionBatch, QualityCheck, PackagingRecord, FoodProductionRecord
from .serializers import (
    FoodProductSerializer, 
    ProductionBatchSerializer,
    ProductionBatchCreateSerializer,
    QualityCheckSerializer,
    PackagingRecordSerializer,
    FoodProductionRecordSerializer
)

class FoodProductViewSet(viewsets.ModelViewSet):
    queryset = FoodProduct.objects.filter(is_active=True)
    serializer_class = FoodProductSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ['name', 'product_code']
    filterset_fields = ['unit_of_measure']
    ordering_fields = ['name', 'created_at']

class ProductionBatchViewSet(viewsets.ModelViewSet):
    queryset = ProductionBatch.objects.select_related('product', 'created_by').all()
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ['batch_number', 'product__name', 'supervisor']
    filterset_fields = ['status', 'shift', 'production_date', 'product']
    ordering_fields = ['production_date', 'created_at', 'batch_number']

    def get_serializer_class(self):
        if self.action in ['create', 'update', 'partial_update']:
            return ProductionBatchCreateSerializer
        return ProductionBatchSerializer

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=['post'])
    def start_production(self, request, pk=None):
        """Start a production batch"""
        batch = self.get_object()
        if batch.status != 'draft':
            return Response(
                {'error': 'Batch can only be started from draft status'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        batch.status = 'in_progress'
        batch.save()
        return Response(ProductionBatchSerializer(batch).data)

    @action(detail=True, methods=['post'])
    def complete_production(self, request, pk=None):
        """Complete a production batch"""
        batch = self.get_object()
        actual_quantity = request.data.get('actual_quantity')
        
        if not actual_quantity:
            return Response(
                {'error': 'Actual quantity is required to complete production'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        batch.actual_quantity = actual_quantity
        batch.status = 'completed'
        batch.save()
        return Response(ProductionBatchSerializer(batch).data)

class QualityCheckViewSet(viewsets.ModelViewSet):
    queryset = QualityCheck.objects.select_related('batch', 'batch__product').all()
    serializer_class = QualityCheckSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['check_type', 'passed', 'batch__product']
    ordering_fields = ['check_date', 'created_at']

class PackagingRecordViewSet(viewsets.ModelViewSet):
    queryset = PackagingRecord.objects.select_related('batch', 'batch__product').all()
    serializer_class = PackagingRecordSerializer
    filter_backends = [DjangoFilterBackend, OrderingFilter]
    filterset_fields = ['package_type', 'batch__product']
    ordering_fields = ['packaging_date', 'created_at']


class FoodProductionRecordViewSet(viewsets.ModelViewSet):
    queryset = FoodProductionRecord.objects.all()
    serializer_class = FoodProductionRecordSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]
    search_fields = ['product', 'source', 'comments']
    filterset_fields = ['product', 'status', 'date', 'week', 'month']
    ordering_fields = ['date', 'processing_date', 'created_at']

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=False, methods=['post'])
    def bulk(self, request):
        """Bulk create production records from Excel data"""
        records_data = request.data.get('records', [])
        
        created_records = []
        errors = []
        
        for index, record_data in enumerate(records_data):
            serializer = self.get_serializer(data=record_data)
            if serializer.is_valid():
                try:
                    record = serializer.save(created_by=request.user)
                    created_records.append(record)
                except Exception as e:
                    errors.append(f"Row {index + 1}: {str(e)}")
            else:
                errors.append(f"Row {index + 1}: {serializer.errors}")
        
        if errors:
            return Response({
                'success': False,
                'saved_count': len(created_records),
                'errors': errors,
                'message': f'Created {len(created_records)} records with {len(errors)} errors'
            }, status=status.HTTP_207_MULTI_STATUS)
        
        return Response({
            'success': True,
            'saved_count': len(created_records),
            'message': f'Successfully created {len(created_records)} records'
        })

    @action(detail=False, methods=['get'])
    def dashboard_stats(self, request):
        """Get dashboard statistics for production records"""
        total_records = self.get_queryset().count()
        
        # Calculate totals
        from django.db.models import Sum, Avg
        stats = self.get_queryset().aggregate(
            total_tons=Sum('tons_received'),
            total_bags=Sum('bags_produced'),
            avg_yield=Avg('yield_per_ton')
        )
        
        # Get recent entries
        recent_entries = self.get_queryset().order_by('-date')[:5]
        
        return Response({
            'success': True,
            'data': {
                'total_production': float(stats['total_tons'] or 0),
                'bags_produced': float(stats['total_bags'] or 0),
                'avg_yield': float(stats['avg_yield'] or 0),
                'total_records': total_records,
                'recent_entries': FoodProductionRecordSerializer(recent_entries, many=True).data
            }
        })