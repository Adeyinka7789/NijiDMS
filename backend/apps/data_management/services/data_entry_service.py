# backend/apps/data_management/services/data_entry_service.py
import pandas as pd
import io
from datetime import datetime
from django.db import transaction
from django.http import HttpResponse
from ...models import DataEntry

class DataEntryService:
    
    @staticmethod
    def get_department_stats(department):
        entries = DataEntry.objects.filter(department=department)
        
        return {
            'overview': {
                'total_entries': entries.count(),
                'entries_today': entries.filter(entry_date=datetime.now().date()).count(),
                'efficiency': DataEntryService.calculate_efficiency(entries)
            },
            'status_distribution': {
                'DRAFT': entries.filter(status='DRAFT').count(),
                'SUBMITTED': entries.filter(status='SUBMITTED').count(),
                'APPROVED': entries.filter(status='APPROVED').count(),
                'REJECTED': entries.filter(status='REJECTED').count()
            }
        }
    
    @staticmethod
    def calculate_efficiency(entries):
        approved = entries.filter(status='APPROVED').count()
        total = entries.count()
        return round((approved / total) * 100, 2) if total > 0 else 0
    
    @staticmethod
    @transaction.atomic
    def bulk_import_from_excel(file, department, user):
        df = pd.read_excel(file)
        results = {
            'successful': 0,
            'failed': 0,
            'errors': []
        }
        
        for index, row in df.iterrows():
            try:
                # Generate reference number
                ref_number = f"{department.slug.upper()}-{datetime.now().strftime('%Y%m%d')}-{DataEntry.objects.filter(department=department).count() + 1:04d}"
                
                DataEntry.objects.create(
                    data=row.to_dict(),
                    created_by=user,
                    department=department,
                    reference_number=ref_number,
                    entry_date=datetime.now().date(),
                    status='DRAFT'
                )
                results['successful'] += 1
            except Exception as e:
                results['failed'] += 1
                results['errors'].append({
                    'row': index + 2,
                    'error': str(e)
                })
        
        return results
    
    @staticmethod
    def export_to_excel(entries):
        data = []
        for entry in entries:
            row_data = {
                'reference_number': entry.reference_number,
                'entry_date': entry.entry_date,
                'status': entry.status,
                'created_by': entry.created_by.username,
                **entry.data  # Unpack the JSON data
            }
            data.append(row_data)
        
        df = pd.DataFrame(data)
        
        # Create Excel response
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Data', index=False)
        
        output.seek(0)
        response = HttpResponse(
            output.getvalue(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename="niji_data_export.xlsx"'
        return response