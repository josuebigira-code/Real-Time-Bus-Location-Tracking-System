
from django.db import models
from django.contrib.auth.models import User


class Driver(models.Model):

    STATUS_CHOICES = [
        ('AVAILABLE', 'Available'),
        ('ON_TRIP', 'On Trip'),
        ('OFF_DUTY', 'Off Duty'),
        ('SUSPENDED', 'Suspended'),
    ]

    # One-to-One: One User has one Driver profile.
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='driver_profile'
    )

    # One-to-Many: One Operator can have many Drivers.
    operator = models.ForeignKey(
        'routes.TransportOperator',
        on_delete=models.PROTECT,
        related_name='drivers'
    )

    assigned_bus = models.ForeignKey(
        'buses.Bus',
        on_delete=models.PROTECT,
        related_name='assigned_drivers',
        blank=True,
        null=True,
    )

    assigned_route = models.ForeignKey(
        'routes.Route',
        on_delete=models.PROTECT,
        related_name='assigned_drivers',
        blank=True,
        null=True,
    )

    license_number = models.CharField(
        max_length=50,
        unique=True
    )

    license_expiry_date = models.DateField()

    phone_number = models.CharField(max_length=20)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='AVAILABLE'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.license_number}"
