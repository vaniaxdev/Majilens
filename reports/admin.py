from django.contrib import admin
from .models import WaterReport


@admin.register(WaterReport)
class WaterReportAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'report_type',
        'county',
        'reported_by',
        'status',
        'created_at',
    )

    list_filter = ('report_type', 'status', 'county')

    search_fields = ('title', 'description', 'location')

    list_editable = ('status',)