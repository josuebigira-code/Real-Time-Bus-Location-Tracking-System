
from django.db import models


class Bus(models.Model):

    STATUS_CHOICES = [
        ('ACTIVE', 'Active'),
        ('INACTIVE', 'Inactive'),
        ('MAINTENANCE', 'Under Maintenance'),
    ]

    # One-to-Many: One operator can own many buses.
    operator = models.ForeignKey(
        'routes.TransportOperator',
        on_delete=models.PROTECT,
        related_name='buses'
    )

    registration_number = models.CharField(
        max_length=30,
        unique=True
    )

    model = models.CharField(max_length=100)

    manufacturer = models.CharField(max_length=100)

    capacity = models.PositiveIntegerField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='ACTIVE'
    )

    gps_device_id = models.CharField(
        max_length=100,
        unique=True,
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.registration_number
