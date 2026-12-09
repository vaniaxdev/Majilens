
from django.urls import path
from . import views

urlpatterns = [
    path('', views.mpesa_home, name='mpesa_home'),

    path('callback/', views.mpesa_callback, name='mpesa_callback'),

    path('pay/', views.initiate_payment, name='initiate_payment'),

    path(
        'check-status/',
        views.check_latest_payment_status,
        name='check_latest_payment_status'
    ),

    path(
        'transactions/',
        views.transaction_history,
        name='transaction_history'
    ),

    path(
        'receipt/<int:transaction_id>/',
        views.payment_receipt,
        name='payment_receipt'
    ),
]
