from django.contrib import admin
from .models import WasteRecord

@admin.register(WasteRecord)
class WasteRecordAdmin(admin.ModelAdmin):
    list_display  = [
        'id', 'raw_material', 'production_process',
        'waste_type', 'waste_quantity_kg',
        'predicted_strategy', 'confidence', 'created_at'
    ]
    list_filter   = ['predicted_strategy', 'raw_material', 'production_process', 'hazardous']
    search_fields = ['raw_material', 'production_process', 'waste_type']
    readonly_fields = ['predicted_strategy', 'confidence', 'action_taken', 'created_at']
    ordering      = ['-created_at']
