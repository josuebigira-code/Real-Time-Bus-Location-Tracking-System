
from django.conf import settings
from django.db import models


ROUTE_DIRECTION_CHOICES = [
    ('OUTBOUND', 'Outbound'),
    ('INBOUND', 'Inbound'),
]


class DataSource(models.Model):
    SOURCE_KIND_CHOICES = [
        ('GTFS', 'GTFS transit feed'),
        ('OSM', 'OpenStreetMap'),
        ('OPERATOR', 'Transport operator'),
        ('OTHER', 'Other verified source'),
    ]
    STATUS_CHOICES = [
        ('PENDING', 'Pending verification'),
        ('VERIFIED', 'Verified'),
        ('REJECTED', 'Rejected'),
    ]

    name = models.CharField(max_length=180)
    kind = models.CharField(max_length=20, choices=SOURCE_KIND_CHOICES)
    url = models.URLField(blank=True)
    provider = models.CharField(max_length=180, blank=True)
    feed_version = models.CharField(max_length=100, blank=True)
    checksum_sha256 = models.CharField(max_length=64, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    downloaded_at = models.DateTimeField(blank=True, null=True)
    imported_at = models.DateTimeField(blank=True, null=True)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['-imported_at', 'name']

    def __str__(self):
        return f"{self.name} ({self.get_status_display()})"


class TransportOperator(models.Model):

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='operator_profile',
        blank=True,
        null=True,
    )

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
    source_identifier = models.CharField(max_length=100, blank=True, null=True, unique=True)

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


class KigaliArea(models.Model):
    name = models.CharField(max_length=180)
    address = models.CharField(max_length=500, blank=True)
    latitude = models.DecimalField(max_digits=10, decimal_places=7)
    longitude = models.DecimalField(max_digits=10, decimal_places=7)
    osm_type = models.CharField(max_length=16)
    osm_id = models.CharField(max_length=32)
    place_type = models.CharField(max_length=60, blank=True)
    is_active = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        constraints = [
            models.UniqueConstraint(
                fields=['osm_type', 'osm_id'],
                name='unique_kigali_area_osm_object',
            ),
        ]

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

    source_identifier = models.CharField(max_length=100, blank=True, null=True, unique=True)
    source_url = models.URLField(blank=True)
    source_is_validated = models.BooleanField(default=False)
    reported_distance_km = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        blank=True,
        null=True,
    )
    geometry_geojson = models.TextField(blank=True)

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

    direction = models.CharField(
        max_length=10,
        choices=ROUTE_DIRECTION_CHOICES,
        default='OUTBOUND',
    )

    distance_from_start_km = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        blank=True,
        null=True
    )

    class Meta:
        ordering = ['direction', 'stop_order']

        constraints = [
            models.UniqueConstraint(
                fields=['route', 'direction', 'stop_order'],
                name='unique_route_direction_order',
            ),
        ]

    def __str__(self):
        return (
            f"{self.route} - {self.get_direction_display()} stop "
            f"{self.stop_order}: {self.bus_stop}"
        )


class Schedule(models.Model):
    WEEKDAY_CHOICES = [
        ('MON', 'Monday'),
        ('TUE', 'Tuesday'),
        ('WED', 'Wednesday'),
        ('THU', 'Thursday'),
        ('FRI', 'Friday'),
        ('SAT', 'Saturday'),
        ('SUN', 'Sunday'),
    ]

    VERIFICATION_CHOICES = [
        ('UNVERIFIED', 'Unverified'),
        ('VERIFIED', 'Verified'),
    ]

    route = models.ForeignKey(
        Route,
        on_delete=models.CASCADE,
        related_name='schedules',
    )
    bus = models.ForeignKey(
        'buses.Bus',
        on_delete=models.SET_NULL,
        related_name='schedules',
        blank=True,
        null=True,
    )
    direction = models.CharField(
        max_length=10,
        choices=ROUTE_DIRECTION_CHOICES,
        default='OUTBOUND',
    )
    weekday = models.CharField(max_length=3, choices=WEEKDAY_CHOICES)
    departure_time = models.TimeField()
    effective_from = models.DateField()
    effective_until = models.DateField(blank=True, null=True)
    verification_status = models.CharField(
        max_length=10,
        choices=VERIFICATION_CHOICES,
        default='UNVERIFIED',
    )
    source_name = models.CharField(max_length=180, blank=True)
    source_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['weekday', 'departure_time']
        constraints = [
            models.UniqueConstraint(
                fields=['route', 'direction', 'weekday', 'departure_time'],
                name='unique_schedule_departure',
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(effective_until__isnull=True)
                    | models.Q(effective_until__gte=models.F('effective_from'))
                ),
                name='schedule_valid_date_range',
            ),
            models.CheckConstraint(
                condition=(
                    ~models.Q(verification_status='VERIFIED')
                    | ~models.Q(source_name='')
                ),
                name='verified_schedule_has_source',
            ),
        ]

    def __str__(self):
        return (
            f"{self.route.route_code} {self.get_direction_display()} "
            f"{self.get_weekday_display()} {self.departure_time}"
        )


class Fare(models.Model):
    VERIFICATION_CHOICES = [
        ('UNVERIFIED', 'Unverified'),
        ('VERIFIED', 'Verified'),
    ]

    route = models.ForeignKey(
        Route,
        on_delete=models.CASCADE,
        related_name='fares',
    )
    fare_type = models.CharField(max_length=40, default='Standard')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    currency = models.CharField(max_length=3, default='RWF')
    effective_from = models.DateField()
    effective_until = models.DateField(blank=True, null=True)
    verification_status = models.CharField(
        max_length=10,
        choices=VERIFICATION_CHOICES,
        default='UNVERIFIED',
    )
    source_name = models.CharField(max_length=180, blank=True)
    source_url = models.URLField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['route', 'fare_type', '-effective_from']
        constraints = [
            models.CheckConstraint(
                condition=models.Q(amount__gte=0),
                name='fare_amount_nonnegative',
            ),
            models.CheckConstraint(
                condition=(
                    models.Q(effective_until__isnull=True)
                    | models.Q(effective_until__gte=models.F('effective_from'))
                ),
                name='fare_valid_date_range',
            ),
            models.CheckConstraint(
                condition=(
                    ~models.Q(verification_status='VERIFIED')
                    | ~models.Q(source_name='')
                ),
                name='verified_fare_has_source',
            ),
        ]

    def __str__(self):
        return f"{self.route.route_code} {self.fare_type}: {self.amount} {self.currency}"
