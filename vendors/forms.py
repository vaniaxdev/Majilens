
from django import forms
from .models import Vendor, VendorPrice


class VendorRegistrationForm(forms.ModelForm):

    class Meta:
        model = Vendor

        fields = [
            'business_name',
            'description',
            'county',
            'location',
            'latitude',
            'longitude',
            'contact_phone',
        ]

        widgets = {
            'business_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your business name'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Describe your water supply business',
                'rows': 4
            }),
            'county': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your county'
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter your business location'
            }),
            'latitude': forms.HiddenInput(),
            'longitude': forms.HiddenInput(),
            'contact_phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. 0712345678'
            }),
        }


class VendorPriceForm(forms.ModelForm):

    class Meta:
        model = VendorPrice

        fields = [
            'container_size_litres',
            'price',
            'is_available',
        ]

        widgets = {
            'container_size_litres': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1,
                'placeholder': 'Container size in litres'
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0.01,
                'step': '0.01',
                'placeholder': 'Price in KSh'
            }),
            'is_available': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
        }
