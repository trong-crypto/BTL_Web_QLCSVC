from django.contrib import admin
from .models import Building, Room, Equipment, MaintenanceRequest, MaintenanceLog
from .models import Asset
from .models import AssetMaintenanceRequest

@admin.register(Building)
class BuildingAdmin(admin.ModelAdmin):
    list_display = ('code', 'name')
    search_fields = ('code', 'name')

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('building', 'room_number', 'room_type', 'capacity')
    list_filter = ('building', 'room_type')
    search_fields = ('room_number', 'building__name')

@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'model', 'room', 'status', 'purchase_date')
    list_filter = ('status', 'room__building', 'room')
    search_fields = ('name', 'model', 'serial_number')

@admin.register(MaintenanceRequest)
class MaintenanceRequestAdmin(admin.ModelAdmin):
    list_display = ('equipment', 'reported_by', 'reported_date', 'priority', 'status')
    list_filter = ('priority', 'status', 'reported_date')
    search_fields = ('equipment__name', 'reported_by__username')

@admin.register(MaintenanceLog)
class MaintenanceLogAdmin(admin.ModelAdmin):
    list_display = ('equipment', 'maintenance_date', 'maintenance_type', 'cost')
    list_filter = ('maintenance_date', 'maintenance_type')
    search_fields = ('equipment__name', 'maintenance_type')


@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ('asset_code', 'name', 'location', 'status')
    list_filter = ('status', 'location__building', 'location')
    search_fields = ('asset_code', 'name')


@admin.register(AssetMaintenanceRequest)
class AssetMaintenanceRequestAdmin(admin.ModelAdmin):
    list_display = ('asset', 'reported_by', 'reported_date', 'status')
    list_filter = ('status', 'reported_date')
    search_fields = ('asset__asset_code', 'asset__name', 'reported_by__username')