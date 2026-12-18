
from django.contrib import admin
from .models import (
    DataSource,
    Fare,
    KigaliArea,
    Route,
    RouteStop,
    Schedule,
    TransportOperator,
    BusStop,
)


@admin.register(DataSource)
class DataSourceAdmin(admin.ModelAdmin):
    list_display = ('name', 'kind', 'provider', 'status', 'feed_version', 'is_active')
    list_filter = ('kind', 'status', 'is_active')
    search_fields = ('name', 'provider', 'url', 'feed_version')

@admin.register(TransportOperator)
class TransportOperatorAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone_number', 'email', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'phone_number', 'email')


@admin.register(BusStop)
class BusStopAdmin(admin.ModelAdmin):
    list_display = ('name', 'latitude', 'longitude', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'address')


@admin.register(KigaliArea)
class KigaliAreaAdmin(admin.ModelAdmin):
    list_display = ('name', 'address', 'place_type', 'is_active', 'updated_at')
    list_filter = ('is_active', 'place_type')
    search_fields = ('name', 'address', 'osm_id')


class RouteStopInline(admin.TabularInline):
    model = RouteStop
    extra = 1


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = (
        'route_code',
        'name',
        'operator',
        'origin',
        'destination',
        'is_active',
    )

    list_filter = ('is_active', 'operator')
    search_fields = ('route_code', 'name', 'origin', 'destination')
    inlines = [RouteStopInline]


@admin.register(RouteStop)
class RouteStopAdmin(admin.ModelAdmin):
    list_display = ('route', 'direction', 'bus_stop', 'stop_order')
    list_filter = ('route', 'direction')


@admin.register(Schedule)
class ScheduleAdmin(admin.ModelAdmin):
    list_display = (
        'route',
        'direction',
        'weekday',
        'departure_time',
        'verification_status',
        'is_active',
    )
    list_filter = ('verification_status', 'weekday', 'direction', 'is_active')
    search_fields = ('route__route_code', 'route__name', 'source_name')


@admin.register(Fare)
class FareAdmin(admin.ModelAdmin):
    list_display = (
        'route',
        'fare_type',
        'amount',
        'currency',
        'verification_status',
        'is_active',
    )
    list_filter = ('verification_status', 'currency', 'is_active')
    search_fields = ('route__route_code', 'route__name', 'source_name')
