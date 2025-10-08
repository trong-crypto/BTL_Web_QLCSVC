from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('rooms/', views.room_list, name='room_list'),
    path('rooms/<int:id>/', views.room_detail, name='room_detail'),
    path('equipment/', views.equipment_list, name='equipment_list'),
    path('equipment/<int:id>/', views.equipment_detail, name='equipment_detail'),
    path('equipment/<int:equipment_id>/report/', views.report_maintenance, name='report_maintenance'),
    path('maintenance/', views.maintenance_list, name='maintenance_list'),
    path('maintenance/<int:id>/', views.maintenance_detail, name='maintenance_detail'),
    # Assets CRUD
    path('assets/', views.asset_list, name='asset_list'),
    path('assets/add/', views.asset_create, name='asset_create'),
    path('assets/<int:id>/', views.asset_detail, name='asset_detail'),
    path('assets/<int:id>/edit/', views.asset_edit, name='asset_edit'),
    path('assets/<int:id>/delete/', views.asset_delete, name='asset_delete'),
    # Asset maintenance
    path('assets/<int:asset_id>/report/', views.submit_asset_maintenance, name='submit_asset_maintenance'),
    path('reports/', views.asset_maintenance_list, name='asset_maintenance_list'),
    path('reports/<int:id>/', views.asset_maintenance_detail, name='asset_maintenance_detail'),
]