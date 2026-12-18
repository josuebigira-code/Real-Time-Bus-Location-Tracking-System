from django.conf import settings
from django.db import models


TRIP_DIRECTION_CHOICES = [
    ('OUTBOUND', 'Outbound'),
    ('INBOUND', 'Inbound'),
]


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

    direction = models.CharField(
        max_length=10,
        choices=TRIP_DIRECTION_CHOICES,
        default='OUTBOUND',
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='SCHEDULED'
    )

    started_at = models.DateTimeField(blank=True, null=True)
    ended_at = models.DateTimeField(blank=True, null=True)
    scheduled_for = models.DateTimeField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['bus'],
                condition=models.Q(status='IN_PROGRESS'),
                name='unique_active_trip_per_bus',
            ),
            models.UniqueConstraint(
                fields=['driver'],
                condition=models.Q(status='IN_PROGRESS'),
                name='unique_active_trip_per_driver',
            ),
        ]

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

    accuracy_meters = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        blank=True,
        null=True,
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


class SeatReservation(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending driver approval'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
    ]

    trip = models.ForeignKey(
        Trip,
        on_delete=models.CASCADE,
        related_name='seat_reservations',
    )
    passenger = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='seat_reservations',
    )
    boarding_stop = models.ForeignKey(
        'routes.BusStop',
        on_delete=models.PROTECT,
        related_name='boarding_reservations',
    )
    destination_stop = models.ForeignKey(
        'routes.BusStop',
        on_delete=models.PROTECT,
        related_name='destination_reservations',
    )
    requested_passengers = models.PositiveSmallIntegerField(default=1)
    approved_passengers = models.PositiveSmallIntegerField(default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['trip', 'passenger'],
                name='unique_seat_reservation_per_passenger_trip',
            ),
            models.CheckConstraint(
                condition=models.Q(requested_passengers__gte=1),
                name='seat_reservation_requested_positive',
            ),
            models.CheckConstraint(
                condition=models.Q(approved_passengers__lte=models.F('requested_passengers')),
                name='seat_reservation_approved_not_over_requested',
            ),
        ]

    def __str__(self):
        return f"{self.passenger} - {self.trip} ({self.status})"