
from django.contrib import admin
from .models import Commuter, SavedStop, FavouriteRoute


class SavedStopInline(admin.TabularInline):
    model = SavedStop
    extra = 1


@admin.register(Commuter)
class CommuterAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone_number', 'created_at')
    search_fields = ('user__username', 'user__email', 'phone_number')
    inlines = [SavedStopInline]


@admin.register(SavedStop)
class SavedStopAdmin(admin.ModelAdmin):
    list_display = ('commuter', 'bus_stop', 'saved_at')
    list_filter = ('bus_stop',)
    search_fields = ('commuter__user__username', 'bus_stop__name')


@admin.register(FavouriteRoute)
class FavouriteRouteAdmin(admin.ModelAdmin):
    list_display = ('commuter', 'route', 'saved_at')
    list_filter = ('route',)
    search_fields = ('commuter__user__username', 'route__route_code', 'route__name')
