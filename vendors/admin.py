from django.contrib import admin
from .models import Vendor, VendorPrice


class VendorPriceInline(admin.TabularInline):
    model = VendorPrice
    extra = 1


@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = (
        'business_name',
        'user',
        'county',
        'location',
        'contact_phone',
        'is_verified',
        'is_active',
    )

    list_filter = ('county', 'is_verified', 'is_active')

    search_fields = (
        'business_name',
        'county',
        'location',
        'contact_phone',
    )

    inlines = [VendorPriceInline]


@admin.register(VendorPrice)
class VendorPriceAdmin(admin.ModelAdmin):
    list_display = (
        'vendor',
        'container_size_litres',
        'price',
        'is_available',
        'updated_at',
    )

    list_filter = ('container_size_litres', 'is_available')
    search_fields = ('vendor__business_name',)