
from django.db import models


class TransportOperator(models.Model):

    name = models.CharField(max_length=150)

    registration_number = models.CharField(
        max_length=50,
        blank=True,
        null=True,
        unique=True
    )

    phone_number = models.CharField(max_length=20)

    email = models.EmailField(blank=True, null=True)

    address = models.CharField(max_length=255, blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class BusStop(models.Model):

    name = models.CharField(max_length=150)

    address = models.CharField(max_length=255, blank=True)

    latitude = models.DecimalField(
        max_digits=10,
        decimal_places=7
    )

    longitude = models.DecimalField(
        max_digits=10,
        decimal_places=7
    )

    description = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Route(models.Model):

    operator = models.ForeignKey(
        TransportOperator,
        on_delete=models.PROTECT,
        related_name='routes'
    )

    route_code = models.CharField(max_length=30)

    name = models.CharField(max_length=150)

    origin = models.CharField(max_length=150)

    destination = models.CharField(max_length=150)

    description = models.TextField(blank=True)

    is_active = models.BooleanField(default=True)

    # Many-to-Many: A route can contain many bus stops,
    # and a bus stop can belong to many routes.
    bus_stops = models.ManyToManyField(
        BusStop,
        through='RouteStop',
        related_name='routes'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['operator', 'route_code'],
                name='unique_route_code_per_operator'
            )
        ]

    def __str__(self):
        return f"{self.route_code} - {self.name}"


class RouteStop(models.Model):

    # One-to-Many: One Route has many RouteStop records.
    route = models.ForeignKey(
        Route,
        on_delete=models.CASCADE,
        related_name='route_stops'
    )

    # One-to-Many: One BusStop can appear in many RouteStop records.
    bus_stop = models.ForeignKey(
        BusStop,
        on_delete=models.PROTECT,
        related_name='route_stops'
    )

    stop_order = models.PositiveIntegerField()

    distance_from_start_km = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        blank=True,
        null=True
    )

    class Meta:
        ordering = ['stop_order']

        constraints = [
            models.UniqueConstraint(
                fields=['route', 'stop_order'],
                name='unique_stop_order_per_route'
            ),
            models.UniqueConstraint(
                fields=['route', 'bus_stop'],
                name='unique_bus_stop_per_route'
            )
        ]

    def __str__(self):
        return f"{self.route} - Stop {self.stop_order}: {self.bus_stop}"
