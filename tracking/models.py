from django.db import models


class Trip(models.Model):

    STATUS_CHOICES = [
        ('SCHEDULED', 'Scheduled'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]

    bus = models.ForeignKey(
        'buses.Bus',
        on_delete=models.PROTECT,
        related_name='trips'
    )

    driver = models.ForeignKey(
        'drivers.Driver',
        on_delete=models.PROTECT,
        related_name='trips'
    )

    route = models.ForeignKey(
        'routes.Route',
        on_delete=models.PROTECT,
        related_name='trips'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='SCHEDULED'
    )

    started_at = models.DateTimeField(blank=True, null=True)
    ended_at = models.DateTimeField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.bus} - {self.route} - {self.status}"


class BusLocation(models.Model):

    trip = models.ForeignKey(
        Trip,
        on_delete=models.CASCADE,
        related_name='locations'
    )

    latitude = models.DecimalField(
        max_digits=10,
        decimal_places=7
    )

    longitude = models.DecimalField(
        max_digits=10,
        decimal_places=7
    )

    speed_kmh = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        blank=True,
        null=True
    )

    heading_degrees = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        blank=True,
        null=True
    )

    recorded_at = models.DateTimeField()

    def __str__(self):
        return f"{self.trip} - {self.recorded_at}"


class ArrivalEstimate(models.Model):

    trip = models.ForeignKey(
        Trip,
        on_delete=models.CASCADE,
        related_name='arrival_estimates'
    )

    bus_stop = models.ForeignKey(
        'routes.BusStop',
        on_delete=models.PROTECT,
        related_name='arrival_estimates'
    )

    estimated_arrival_at = models.DateTimeField()

    distance_meters = models.PositiveIntegerField(
        blank=True,
        null=True
    )

    duration_seconds = models.PositiveIntegerField(
        blank=True,
        null=True
    )

    calculated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.trip} - {self.bus_stop}"