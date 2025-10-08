from datetime import timezone
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from .models import Building, Room, Equipment, MaintenanceRequest, MaintenanceLog
from .forms import MaintenanceRequestForm
from .models import Asset
from .forms import AssetForm
from .models import AssetMaintenanceRequest
from .forms import AssetMaintenanceRequestForm

def is_admin(user):
    return user.is_staff

def index(request):
    buildings = Building.objects.all().count()
    rooms = Room.objects.all().count()
    equipment = Equipment.objects.all().count()
    pending_requests = MaintenanceRequest.objects.filter(status='pending').count()
    
    context = {
        'buildings': buildings,
        'rooms': rooms,
        'equipment': equipment,
        'pending_requests': pending_requests,
    }
    return render(request, 'facilities/index.html', context)

def room_list(request):
    rooms = Room.objects.all().select_related('building')
    room_type = request.GET.get('room_type')
    building = request.GET.get('building')
    
    if room_type:
        rooms = rooms.filter(room_type=room_type)
    if building:
        rooms = rooms.filter(building_id=building)
    
    buildings = Building.objects.all()
    
    context = {
        'rooms': rooms,
        'buildings': buildings,
    }
    return render(request, 'facilities/room_list.html', context)

def room_detail(request, id):
    room = get_object_or_404(Room, id=id)
    equipment = Equipment.objects.filter(room=room)
    
    context = {
        'room': room,
        'equipment': equipment,
    }
    return render(request, 'facilities/room_detail.html', context)

def equipment_list(request):
    equipment_list = Equipment.objects.all().select_related('room', 'room__building')
    status = request.GET.get('status')
    room = request.GET.get('room')
    
    if status:
        equipment_list = equipment_list.filter(status=status)
    if room:
        equipment_list = equipment_list.filter(room_id=room)
    
    rooms = Room.objects.all()
    
    context = {
        'equipment_list': equipment_list,
        'rooms': rooms,
    }
    return render(request, 'facilities/equipment_list.html', context)

def equipment_detail(request, id):
    equipment = get_object_or_404(Equipment, id=id)
    maintenance_requests = MaintenanceRequest.objects.filter(equipment=equipment)
    maintenance_logs = MaintenanceLog.objects.filter(equipment=equipment)
    
    context = {
        'equipment': equipment,
        'maintenance_requests': maintenance_requests,
        'maintenance_logs': maintenance_logs,
    }
    return render(request, 'facilities/equipment_detail.html', context)


def asset_list(request):
    assets = Asset.objects.all().select_related('location', 'location__building')
    status = request.GET.get('status')
    if status:
        assets = assets.filter(status=status)

    context = {
        'assets': assets,
    }
    return render(request, 'facilities/asset_list.html', context)


def asset_detail(request, id):
    asset = get_object_or_404(Asset, id=id)
    context = {'asset': asset}
    return render(request, 'facilities/asset_detail.html', context)


@login_required
def asset_create(request):
    if request.method == 'POST':
        form = AssetForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('asset_list')
    else:
        form = AssetForm()
    return render(request, 'facilities/asset_form.html', {'form': form, 'title': 'Add Asset'})


@login_required
def asset_edit(request, id):
    asset = get_object_or_404(Asset, id=id)
    if request.method == 'POST':
        form = AssetForm(request.POST, instance=asset)
        if form.is_valid():
            form.save()
            return redirect('asset_detail', id=asset.id)
    else:
        form = AssetForm(instance=asset)
    return render(request, 'facilities/asset_form.html', {'form': form, 'title': 'Edit Asset'})


@login_required
def asset_delete(request, id):
    asset = get_object_or_404(Asset, id=id)
    if request.method == 'POST':
        asset.delete()
        return redirect('asset_list')
    return render(request, 'facilities/asset_confirm_delete.html', {'asset': asset})


@login_required
def submit_asset_maintenance(request, asset_id):
    asset = get_object_or_404(Asset, id=asset_id)
    if request.method == 'POST':
        form = AssetMaintenanceRequestForm(request.POST)
        if form.is_valid():
            mr = form.save(commit=False)
            mr.asset = asset
            mr.reported_by = request.user
            mr.save()
            # optionally update asset status
            asset.status = 'under_maintenance'
            asset.save()
            return redirect('asset_detail', id=asset.id)
    else:
        form = AssetMaintenanceRequestForm()
    return render(request, 'facilities/report_form.html', {'form': form, 'asset': asset})


@login_required
def asset_maintenance_list(request):
    # staff or admin view to list all asset maintenance requests
    requests_qs = AssetMaintenanceRequest.objects.all().select_related('asset', 'reported_by')
    status = request.GET.get('status')
    if status:
        requests_qs = requests_qs.filter(status=status)
    context = {'requests': requests_qs}
    return render(request, 'facilities/report_list.html', context)


@login_required
@user_passes_test(is_admin)
def asset_maintenance_detail(request, id):
    mr = get_object_or_404(AssetMaintenanceRequest, id=id)
    if request.method == 'POST':
        mr.status = request.POST.get('status')
        mr.technician_notes = request.POST.get('technician_notes', '')
        if mr.status == 'completed':
            from django.utils import timezone as djtime
            mr.completed_date = djtime.now()
            # when completed, set asset status to ready
            mr.asset.status = 'ready'
            mr.asset.save()
        mr.save()
        return redirect('asset_maintenance_detail', id=id)
    return render(request, 'facilities/report_detail.html', {'request_obj': mr})

@login_required
def report_maintenance(request, equipment_id):
    equipment = get_object_or_404(Equipment, id=equipment_id)
    
    if request.method == 'POST':
        form = MaintenanceRequestForm(request.POST)
        if form.is_valid():
            maintenance_request = form.save(commit=False)
            maintenance_request.equipment = equipment
            maintenance_request.reported_by = request.user
            maintenance_request.save()
            return redirect('equipment_detail', id=equipment.id)
    else:
        form = MaintenanceRequestForm()
    
    context = {
        'form': form,
        'equipment': equipment,
    }
    return render(request, 'facilities/report_maintenance.html', context)

@login_required
@user_passes_test(is_admin)
def maintenance_list(request):
    maintenance_requests = MaintenanceRequest.objects.all().select_related('equipment', 'reported_by')
    status = request.GET.get('status')
    priority = request.GET.get('priority')
    
    if status:
        maintenance_requests = maintenance_requests.filter(status=status)
    if priority:
        maintenance_requests = maintenance_requests.filter(priority=priority)
    
    context = {
        'maintenance_requests': maintenance_requests,
    }
    return render(request, 'facilities/maintenance_list.html', context)

@login_required
@user_passes_test(is_admin)
def maintenance_detail(request, id):
    maintenance_request = get_object_or_404(MaintenanceRequest, id=id)
    
    if request.method == 'POST':
        maintenance_request.status = request.POST.get('status')
        maintenance_request.resolution_description = request.POST.get('resolution_description')
        if maintenance_request.status == 'completed':
            maintenance_request.completed_date = timezone.now()
        maintenance_request.save()
        return redirect('maintenance_detail', id=id)
    
    context = {
        'maintenance_request': maintenance_request,
    }
    return render(request, 'facilities/maintenance_detail.html', context)