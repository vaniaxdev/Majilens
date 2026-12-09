
from django.urls import path
from . import views

urlpatterns = [
    path('', views.vendor_list, name='vendor_list'),

    path(
        'register/',
        views.register_vendor,
        name='register_vendor'
    ),

    path(
        'edit-profile/',
        views.edit_vendor_profile,
        name='edit_vendor_profile'
    ),

    path(
        'manage-prices/',
        views.manage_vendor_prices,
        name='manage_vendor_prices'
    ),

    path(
        'edit-price/<int:price_id>/',
        views.edit_vendor_price,
        name='edit_vendor_price'
    ),

    path(
        'compare-prices/',
        views.compare_prices,
        name='compare_prices'
    ),
]
