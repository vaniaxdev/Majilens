
from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from reports.models import WaterReport
from vendors.models import Vendor, VendorPrice


def water_expenditure_calculator(request):

    result = None

    if request.method == 'POST':

        price_per_container = float(
            request.POST.get('price_per_container', 0)
        )

        containers_per_day = int(
            request.POST.get('containers_per_day', 0)
        )

        weekly_expenditure = (
            price_per_container * containers_per_day * 7
        )

        result = {
            'daily_expenditure': price_per_container * containers_per_day,
            'weekly_expenditure': weekly_expenditure,
            'monthly_expenditure': weekly_expenditure * 4,
        }

    return render(
        request,
        'analytics/water_calculator.html',
        {'result': result}
    )


@login_required
def dashboard(request):

    user = request.user

    # User roles
    is_admin = user.is_staff

    is_water_provider = (
        user.account_type == 'water_provider'
    )

    is_community_member = (
        user.account_type == 'community_member'
    )

    # All platform reports
    all_reports = WaterReport.objects.select_related(
        'reported_by'
    ).order_by('-created_at')

    # Report statistics
    total_reports = all_reports.count()

    pending_reports = all_reports.filter(
        status='pending'
    ).count()

    in_progress_reports = all_reports.filter(
        status='in_progress'
    ).count()

    resolved_reports = all_reports.filter(
        status='resolved'
    ).count()

    # Report categories
    shortage_reports = all_reports.filter(
        report_type='shortage'
    ).count()

    interruption_reports = all_reports.filter(
        report_type='interruption'
    ).count()

    restoration_reports = all_reports.filter(
        report_type='restoration'
    ).count()

    # Vendor statistics
    total_vendors = Vendor.objects.count()

    verified_vendors = Vendor.objects.filter(
        is_verified=True
    ).count()

    unverified_vendors = Vendor.objects.filter(
        is_verified=False
    ).count()

    active_vendors = Vendor.objects.filter(
        is_active=True
    ).count()

    available_prices = VendorPrice.objects.filter(
        is_available=True
    ).count()

    # Personal reports
    my_reports = user.water_reports.order_by(
        '-created_at'
    )

    my_reports_count = my_reports.count()

    my_pending_reports = my_reports.filter(
        status='pending'
    ).count()

    my_in_progress_reports = my_reports.filter(
        status='in_progress'
    ).count()

    my_resolved_reports = my_reports.filter(
        status='resolved'
    ).count()

    # Vendor profile
    vendor_profile = Vendor.objects.filter(
        user=user
    ).first()

    my_vendor_prices = VendorPrice.objects.none()

    my_vendor_prices_count = 0
    my_available_prices = 0

    if vendor_profile:

        my_vendor_prices = vendor_profile.prices.order_by(
            '-updated_at'
        )

        my_vendor_prices_count = my_vendor_prices.count()

        my_available_prices = my_vendor_prices.filter(
            is_available=True
        ).count()

    # Report status chart
    status_chart_labels = [
        'Pending',
        'In Progress',
        'Resolved',
    ]

    status_chart_data = [
        pending_reports,
        in_progress_reports,
        resolved_reports,
    ]

    # Report category chart
    category_chart_labels = [
        'Shortages',
        'Interruptions',
        'Restorations',
    ]

    category_chart_data = [
        shortage_reports,
        interruption_reports,
        restoration_reports,
    ]

    # Vendor statistics chart
    vendor_chart_labels = [
        'Total Vendors',
        'Verified Vendors',
        'Active Vendors',
    ]

    vendor_chart_data = [
        total_vendors,
        verified_vendors,
        active_vendors,
    ]

    # Dashboard context
    context = {

        # User roles
        'is_admin': is_admin,
        'is_water_provider': is_water_provider,
        'is_community_member': is_community_member,

        # Platform report statistics
        'total_reports': total_reports,
        'pending_reports': pending_reports,
        'in_progress_reports': in_progress_reports,
        'resolved_reports': resolved_reports,

        # Report categories
        'shortage_reports': shortage_reports,
        'interruption_reports': interruption_reports,
        'restoration_reports': restoration_reports,

        # Vendor statistics
        'total_vendors': total_vendors,
        'verified_vendors': verified_vendors,
        'unverified_vendors': unverified_vendors,
        'active_vendors': active_vendors,
        'available_prices': available_prices,

        # Personal reports
        'my_reports': my_reports[:5],
        'my_reports_count': my_reports_count,
        'my_pending_reports': my_pending_reports,
        'my_in_progress_reports': my_in_progress_reports,
        'my_resolved_reports': my_resolved_reports,

        # All reports for administrators
        'all_reports': all_reports[:10],

        # Vendor information
        'vendor_profile': vendor_profile,
        'my_vendor_prices': my_vendor_prices[:5],
        'my_vendor_prices_count': my_vendor_prices_count,
        'my_available_prices': my_available_prices,

        # Charts
        'status_chart_labels': status_chart_labels,
        'status_chart_data': status_chart_data,

        'category_chart_labels': category_chart_labels,
        'category_chart_data': category_chart_data,

        'vendor_chart_labels': vendor_chart_labels,
        'vendor_chart_data': vendor_chart_data,
    }

    return render(
        request,
        'analytics/dashboard.html',
        context
    )
