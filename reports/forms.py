from django import forms
from .models import WaterReport


class WaterReportForm(forms.ModelForm):

    class Meta:
        model = WaterReport

        fields = [
            'report_type',
            'title',
            'description',
            'county',
            'location',
        ]

        widgets = {
            'report_type': forms.Select(
                attrs={'class': 'form-select'}
            ),
            'title': forms.TextInput(
                attrs={'class': 'form-control',
                       'placeholder': 'Enter report title'}
            ),
            'description': forms.Textarea(
                attrs={'class': 'form-control',
                       'placeholder': 'Describe the water issue',
                       'rows': 4}
            ),
            'county': forms.TextInput(
                attrs={'class': 'form-control',
                       'placeholder': 'Enter county'}
            ),
            'location': forms.TextInput(
                attrs={'class': 'form-control',
                       'placeholder': 'Enter specific location'}
            ),
        }