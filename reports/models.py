
from django.conf import settings
from django.db import models


class WaterReport(models.Model):

    REPORT_TYPES = [
        ('shortage', 'Water Shortage'),
        ('interruption', 'Water Interruption'),
        ('restoration', 'Water Restoration'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
    ]

    reported_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='water_reports'
    )

    report_type = models.CharField(
        max_length=20,
        choices=REPORT_TYPES
    )

    title = models.CharField(max_length=150)

    description = models.TextField()

    county = models.CharField(max_length=100)

    location = models.CharField(max_length=200)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
