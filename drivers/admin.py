
from django.contrib import admin
from .models import Driver


@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):

    list_display = (
        'user',
        'operator',
        'license_number',
        'license_expiry_date',
        'phone_number',
        'status',
    )

    list_filter = ('status', 'operator')

    search_fields = (
        'user__username',
        'user__first_name',
        'user__last_name',
        'license_number',
        'phone_number',
    )
