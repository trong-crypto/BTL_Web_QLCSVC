from django.db import models
from django.contrib.auth.models import User

class Building(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=10, unique=True)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.code} - {self.name}"

class Room(models.Model):
    ROOM_TYPES = (
        ('classroom', 'Phòng học'),
        ('lab', 'Phòng thí nghiệm'),
        ('office', 'Văn phòng'),
        ('library', 'Thư viện'),
        ('auditorium', 'Giảng đường'),
        ('other', 'Khác'),
    )
    
    building = models.ForeignKey(Building, on_delete=models.CASCADE)
    room_number = models.CharField(max_length=10)
    room_type = models.CharField(max_length=20, choices=ROOM_TYPES)
    capacity = models.IntegerField()
    area = models.DecimalField(max_digits=8, decimal_places=2)
    description = models.TextField(blank=True)
    
    class Meta:
        unique_together = ('building', 'room_number')
    
    def __str__(self):
        return f"{self.building.code}-{self.room_number}"

class Equipment(models.Model):
    EQUIPMENT_STATUS = (
        ('available', 'Sẵn sàng'),
        ('in_use', 'Đang sử dụng'),
        ('maintenance', 'Bảo trì'),
        ('broken', 'Hỏng'),
    )
    
    name = models.CharField(max_length=100)
    model = models.CharField(max_length=100, blank=True)
    serial_number = models.CharField(max_length=100, blank=True)
    purchase_date = models.DateField()
    warranty_expiry = models.DateField(blank=True, null=True)
    price = models.DecimalField(max_digits=12, decimal_places=2)
    room = models.ForeignKey(Room, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=20, choices=EQUIPMENT_STATUS, default='available')
    description = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.name} ({self.model})"

class MaintenanceRequest(models.Model):
    PRIORITY_CHOICES = (
        ('low', 'Thấp'),
        ('medium', 'Trung bình'),
        ('high', 'Cao'),
        ('urgent', 'Khẩn cấp'),
    )
    
    STATUS_CHOICES = (
        ('pending', 'Chờ xử lý'),
        ('in_progress', 'Đang xử lý'),
        ('completed', 'Hoàn thành'),
        ('cancelled', 'Đã hủy'),
    )
    
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE)
    reported_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reported_maintenance')
    reported_date = models.DateTimeField(auto_now_add=True)
    issue_description = models.TextField()
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_maintenance')
    resolution_description = models.TextField(blank=True)
    completed_date = models.DateTimeField(null=True, blank=True)
    
    def __str__(self):
        return f"Bảo trì {self.equipment.name} - {self.get_status_display()}"

class MaintenanceLog(models.Model):
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE)
    maintenance_date = models.DateField()
    maintenance_type = models.CharField(max_length=100)
    description = models.TextField()
    cost = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    performed_by = models.CharField(max_length=100)
    
    def __str__(self):
        return f"{self.equipment.name} - {self.maintenance_type} - {self.maintenance_date}"


class AssetMaintenanceRequest(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('in_progress', 'Processing'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    )

    asset = models.ForeignKey('Asset', on_delete=models.CASCADE, related_name='maintenance_requests')
    reported_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='asset_reported_maintenance')
    reported_date = models.DateTimeField(auto_now_add=True)
    issue_description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='asset_assigned_maintenance')
    technician_notes = models.TextField(blank=True)
    completed_date = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"AssetReport {self.asset.asset_code} - {self.get_status_display()}"


class Asset(models.Model):
    STATUS_CHOICES = (
        ('ready', 'Ready'),
        ('under_maintenance', 'Under maintenance'),
        ('damaged', 'Damaged'),
    )

    asset_code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    # reuse Room for location; nullable to allow generic assets
    location = models.ForeignKey(Room, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='ready')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.asset_code} - {self.name}"