
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import WaterReport

from .forms import WaterReportForm


@login_required
def create_report(request):
    if request.method == 'POST':
        form = WaterReportForm(request.POST)

        if form.is_valid():
            report = form.save(commit=False)
            report.reported_by = request.user
            report.save()

            messages.success(
                request,
                'Your water report has been submitted successfully.'
            )

            return redirect('my_reports')

    else:
        form = WaterReportForm()

    return render(
        request,
        'report/create_report.html',
        {'form': form}
    )
@login_required
def my_reports(request):
    reports = WaterReport.objects.filter(
        reported_by=request.user
    ).order_by('-created_at')

    return render(
        request,
        'report/my_reports.html',
        {'reports': reports}
    )
