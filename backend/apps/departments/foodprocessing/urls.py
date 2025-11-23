from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'products', views.FoodProductViewSet)
router.register(r'batches', views.ProductionBatchViewSet)
router.register(r'quality-checks', views.QualityCheckViewSet)
router.register(r'packaging', views.PackagingRecordViewSet)
router.register(r'records', views.FoodProductionRecordViewSet)  # Add this line

app_name = 'foodprocessing'

urlpatterns = [
    path('', include(router.urls)),
]