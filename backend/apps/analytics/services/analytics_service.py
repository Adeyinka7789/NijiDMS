# backend/apps/analytics/services/analytics_service.py
from django.db.models import Count, Sum, Avg, Q
from django.utils import timezone
from datetime import timedelta
from data_management.models import DataEntry

class AnalyticsService:
    
    @staticmethod
    def get_department_stats(department, date_range=None):
        if not date_range:
            date_range = {
                'start': timezone.now().date() - timedelta(days=30),
                'end': timezone.now().date()
            }
        
        entries = DataEntry.objects.filter(
            department=department,
            entry_date__range=[date_range['start'], date_range['end']]
        )
        
        stats = {
            'overview': {
                'total_entries': entries.count(),
                'entries_today': entries.filter(entry_date=timezone.now().date()).count(),
                'efficiency': AnalyticsService.calculate_efficiency(entries)
            },
            'status_distribution': entries.values('status').annotate(count=Count('id')),
            'daily_trends': AnalyticsService.get_daily_trends(entries, date_range)
        }
        
        return stats
    
    @staticmethod
    def calculate_efficiency(entries):
        approved = entries.filter(status='APPROVED').count()
        total = entries.count()
        return round((approved / total) * 100, 2) if total > 0 else 0
    
    @staticmethod
    def get_daily_trends(entries, date_range):
        # Generate daily counts for the date range
        trends = []
        current_date = date_range['start']
        
        while current_date <= date_range['end']:
            daily_count = entries.filter(entry_date=current_date).count()
            trends.append({
                'date': current_date,
                'count': daily_count
            })
            current_date += timedelta(days=1)
        
        return trends