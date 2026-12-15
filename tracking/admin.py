
from django.contrib import admin
from .models import Trip, BusLocation, ArrivalEstimate


@admin.register(Trip)
class TripAdmin(admin.ModelAdmin):
    list_display = ('bus', 'driver', 'route', 'status', 'started_at')
    list_filter = ('status', 'route')
    search_fields = ('bus__registration_number', 'driver__license_number')


@admin.register(BusLocation)
class BusLocationAdmin(admin.ModelAdmin):
    list_display = (
        'trip',
        'latitude',
        'longitude',
        'speed_kmh',
        'recorded_at',
    )
    list_filter = ('recorded_at',)


@admin.register(ArrivalEstimate)
class ArrivalEstimateAdmin(admin.ModelAdmin):
    list_display = (
        'trip',
        'bus_stop',
        'estimated_arrival_at',
        'distance_meters',
        'calculated_at',
    )
    list_filter = ('bus_stop',)
