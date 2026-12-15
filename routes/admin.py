
from django.contrib import admin
from .models import TransportOperator, Route, BusStop, RouteStop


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
    list_display = ('route', 'bus_stop', 'stop_order')
    list_filter = ('route',)
