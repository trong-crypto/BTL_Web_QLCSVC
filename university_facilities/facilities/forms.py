from django import forms
from .models import MaintenanceRequest
from .models import Asset
from .models import AssetMaintenanceRequest

class MaintenanceRequestForm(forms.ModelForm):
    class Meta:
        model = MaintenanceRequest
        fields = ['issue_description', 'priority']
        widgets = {
            'issue_description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control'}),
            'priority': forms.Select(attrs={'class': 'form-control'}),
        }


class AssetForm(forms.ModelForm):
    class Meta:
        model = Asset
        fields = ['asset_code', 'name', 'description', 'location', 'status']
        widgets = {
            'asset_code': forms.TextInput(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'location': forms.Select(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }


class AssetMaintenanceRequestForm(forms.ModelForm):
    class Meta:
        model = AssetMaintenanceRequest
        fields = ['issue_description']
        widgets = {
            'issue_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }