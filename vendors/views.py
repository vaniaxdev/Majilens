
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.db.models import Q

from accounts.views import water_provider_required
from .forms import VendorRegistrationForm, VendorPriceForm
from .models import Vendor, VendorPrice


@login_required
@water_provider_required
def register_vendor(request):

    if hasattr(request.user, 'vendor_profile'):
        messages.info(
            request,
            'You already have a vendor profile.'
        )
        return redirect('vendor_list')

    if request.method == 'POST':
        form = VendorRegistrationForm(request.POST)

        if form.is_valid():
            vendor = form.save(commit=False)
            vendor.user = request.user
            vendor.save()

            messages.success(
                request,
                'Your vendor profile has been registered successfully.'
            )

            return redirect('vendor_list')

    else:
        form = VendorRegistrationForm()

    return render(
        request,
        'vendors/register_vendor.html',
        {'form': form}
    )


@login_required
@water_provider_required
def edit_vendor_profile(request):

    vendor = get_object_or_404(
        Vendor,
        user=request.user
    )

    if request.method == 'POST':
        form = VendorRegistrationForm(
            request.POST,
            instance=vendor
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Your vendor profile has been updated successfully.'
            )

            return redirect('vendor_list')

    else:
        form = VendorRegistrationForm(instance=vendor)

    return render(
        request,
        'vendors/edit_vendor.html',
        {
            'form': form,
            'vendor': vendor,
            'CARTO_API_KEY': settings.CARTO_API_KEY,
        }
    )


def vendor_list(request):

    vendors = Vendor.objects.filter(is_active=True)

    search_query = request.GET.get('search', '').strip()
    county_filter = request.GET.get('county', '').strip()
    location_filter = request.GET.get('location', '').strip()

    if search_query:
        vendors = vendors.filter(
            Q(business_name__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    if county_filter:
        vendors = vendors.filter(
            county__icontains=county_filter
        )

    if location_filter:
        vendors = vendors.filter(
            location__icontains=location_filter
        )

    vendors = vendors.order_by('business_name')

    counties = Vendor.objects.filter(
        is_active=True
    ).values_list('county', flat=True).distinct().order_by('county')

    return render(
        request,
        'vendors/vendor_list.html',
        {
            'vendors': vendors,
            'search_query': search_query,
            'county_filter': county_filter,
            'location_filter': location_filter,
            'counties': counties,
            'CARTO_API_KEY': settings.CARTO_API_KEY,
        }
    )


@login_required
@water_provider_required
def manage_vendor_prices(request):

    vendor = request.user.vendor_profile

    if request.method == 'POST':
        form = VendorPriceForm(request.POST)

        if form.is_valid():
            price = form.save(commit=False)
            price.vendor = vendor
            price.save()

            messages.success(
                request,
                'Your water price has been added successfully.'
            )

            return redirect('manage_vendor_prices')

    else:
        form = VendorPriceForm()

    prices = VendorPrice.objects.filter(
        vendor=vendor
    ).order_by('container_size_litres')

    return render(
        request,
        'vendors/manage_prices.html',
        {
            'form': form,
            'prices': prices,
            'vendor': vendor,
        }
    )


@login_required
@water_provider_required
def edit_vendor_price(request, price_id):

    vendor = request.user.vendor_profile

    price = get_object_or_404(
        VendorPrice,
        id=price_id,
        vendor=vendor
    )

    if request.method == 'POST':
        form = VendorPriceForm(
            request.POST,
            instance=price
        )

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Your water price has been updated successfully.'
            )

            return redirect('manage_vendor_prices')

    else:
        form = VendorPriceForm(instance=price)

    return render(
        request,
        'vendors/edit_price.html',
        {
            'form': form,
            'price': price,
        }
    )


def compare_prices(request):

    container_size = request.GET.get('size', '20')
    county_filter = request.GET.get('county', '').strip()

    prices = VendorPrice.objects.filter(
        vendor__is_active=True,
        is_available=True
    ).select_related('vendor')

    if container_size.isdigit():
        prices = prices.filter(
            container_size_litres=int(container_size)
        )
    else:
        container_size = '20'
        prices = prices.filter(container_size_litres=20)

    if county_filter:
        prices = prices.filter(
            vendor__county__icontains=county_filter
        )

    prices = prices.order_by('price')

    counties = Vendor.objects.filter(
        is_active=True
    ).values_list('county', flat=True).distinct().order_by('county')

    return render(
        request,
        'vendors/compare_prices.html',
        {
            'prices': prices,
            'container_size': container_size,
            'county_filter': county_filter,
            'counties': counties,
        }
    )
