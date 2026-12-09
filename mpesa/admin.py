
from django.contrib import admin
from .models import MpesaTransaction


@admin.register(MpesaTransaction)
class MpesaTransactionAdmin(admin.ModelAdmin):
    list_display = (
        'phone_number',
        'amount',
        'account_reference',
        'mpesa_receipt_number',
        'status',
        'created_at',
    )

    list_filter = ('status', 'created_at')
    search_fields = (
        'phone_number',
        'mpesa_receipt_number',
        'checkout_request_id',
    )

    readonly_fields = (
        'created_at',
        'updated_at',
    )
