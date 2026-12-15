
from django.contrib import admin
from .models import Bus


@admin.register(Bus)
class BusAdmin(admin.ModelAdmin):

    list_display = (
        'registration_number',
        'manufacturer',
        'model',
        'operator',
        'capacity',
        'status',
    )

    list_filter = ('status', 'operator', 'manufacturer')

    search_fields = (
        'registration_number',
        'manufacturer',
        'model',
        'gps_device_id',
    )
