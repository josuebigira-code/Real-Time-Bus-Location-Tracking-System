import hashlib
import json
from math import asin, cos, radians, sin, sqrt
from functools import wraps
from datetime import timedelta
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.cache import cache
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET, require_POST

from accounts.models import UserProfile
from buses.models import Bus
from commuters.models import Commuter, FavouriteRoute, SavedStop
from drivers.models import Driver
from routes.models import (
    BusStop,
    Fare,
    KigaliArea,
    Route,
    RouteStop,
    Schedule,
    TransportOperator,
)
from tracking.models import ArrivalEstimate, BusLocation, SeatReservation, Trip
from .forms import (
    BusForm,
    BusLocationForm,
    BusStopForm,
    DriverCreateForm,
    DriverForm,
    LoginForm,
    RegistrationForm,
    FareForm,
    RouteForm,
    RouteStopForm,
    ScheduleForm,
    TripForm,
)


TRANSIT_BOUNDS = (-2.95, -0.95, 28.80, 30.95)


def get_role(user):
    if not user.is_authenticated:
        return None
    if user.is_superuser:
        return 'ADMIN'
    profile, _ = UserProfile.objects.get_or_create(user=user)
    return profile.role


def role_required(*roles):
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(request, *args, **kwargs):
            if get_role(request.user) not in roles:
                messages.error(request, 'You do not have permission to access that page.')
                return redirect('home')
            return view(request, *args, **kwargs)
        return wrapped
    return decorator


def dashboard_redirect(user):
    role = get_role(user)
    return {
        'ADMIN': 'admin_dashboard',
        'OPERATOR': 'operator_dashboard',
        'DRIVER': 'driver_dashboard',
        'COMMUTER': 'commuter_home',
    }.get(role, 'commuter_home')


def home(request):
    return render(request, 'home.html')


def about(request):
    return render(request, 'about.html')


def login_page(request):
    if request.user.is_authenticated:
        return redirect(dashboard_redirect(request.user))
    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        messages.success(request, 'Welcome back.')
        return redirect(dashboard_redirect(request.user))
    return render(request, 'accounts/login.html', {'form': form})


def register_page(request):
    if request.user.is_authenticated:
        return redirect(dashboard_redirect(request.user))
    form = RegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save(commit=False)
        user.set_password(form.cleaned_data['password'])
        user.save()
        profile, _ = UserProfile.objects.get_or_create(user=user)
        profile.role = 'COMMUTER'
        profile.phone_number = form.cleaned_data.get('phone_number') or None
        profile.save()
        Commuter.objects.get_or_create(
            user=user,
            defaults={'phone_number': profile.phone_number},
        )
        login(request, user)
        messages.success(request, 'Your commuter account has been created.')
        return redirect('commuter_home')
    return render(request, 'accounts/register.html', {'form': form})


@require_POST
@login_required
def logout_page(request):
    logout(request)
    messages.success(request, 'You have been signed out.')
    return redirect('home')


@role_required('ADMIN')
def admin_dashboard(request):
    context = {
        'total_buses': Bus.objects.count(),
        'total_drivers': Driver.objects.count(),
        'total_routes': Route.objects.count(),
        'total_stops': BusStop.objects.count(),
        'total_users': User.objects.count(),
        'active_trips': Trip.objects.filter(status='IN_PROGRESS').count(),
        'completed_trips': Trip.objects.filter(status='COMPLETED').count(),
    }
    return render(request, 'dashboard/admin_dashboard.html', context)


@role_required('OPERATOR')
def operator_dashboard(request):
    operator = getattr(request.user, 'operator_profile', None)
    if operator is None:
        messages.error(request, 'No transport operator account is linked to this user.')
        return redirect('home')
    buses = Bus.objects.filter(operator=operator)
    drivers = Driver.objects.filter(operator=operator)
    trips = Trip.objects.filter(bus__operator=operator)
    context = {
        'operator': operator,
        'total_buses': buses.count(),
        'total_drivers': drivers.count(),
        'total_routes': Route.objects.filter(operator=operator).count(),
        'active_trips': trips.filter(status='IN_PROGRESS').count(),
    }
    return render(request, 'dashboard/operator_dashboard.html', context)


def _operator_queryset(request, queryset):
    if get_role(request.user) == 'ADMIN':
        return queryset
    operator = getattr(request.user, 'operator_profile', None)
    return queryset.none() if operator is None else queryset.filter(operator=operator)


@role_required('ADMIN', 'OPERATOR')
def bus_list(request):
    queryset = _operator_queryset(request, Bus.objects.select_related('operator'))
    search = request.GET.get('q', '').strip()
    if search:
        queryset = queryset.filter(Q(registration_number__icontains=search) | Q(model__icontains=search))
    buses = Paginator(queryset.order_by('registration_number'), 12).get_page(request.GET.get('page'))
    return render(request, 'buses/bus_list.html', {'buses': buses, 'search': search})


@role_required('ADMIN', 'OPERATOR')
def bus_create(request):
    form = BusForm(request.POST or None)
    if get_role(request.user) == 'OPERATOR':
        form.fields['operator'].queryset = TransportOperator.objects.filter(user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Bus registered successfully.')
        return redirect('bus_list')
    return render(request, 'generic_form.html', {'form': form, 'title': 'Register Bus'})


@role_required('ADMIN', 'OPERATOR')
def bus_edit(request, pk):
    bus = get_object_or_404(_operator_queryset(request, Bus.objects.all()), pk=pk)
    form = BusForm(request.POST or None, instance=bus)
    if get_role(request.user) == 'OPERATOR':
        form.fields['operator'].queryset = TransportOperator.objects.filter(user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Bus updated successfully.')
        return redirect('bus_list')
    return render(request, 'generic_form.html', {'form': form, 'title': 'Edit Bus'})


@role_required('ADMIN', 'OPERATOR')
def bus_delete(request, pk):
    bus = get_object_or_404(_operator_queryset(request, Bus.objects.all()), pk=pk)
    if request.method == 'POST':
        try:
            bus.delete()
            messages.success(request, 'Bus deleted successfully.')
        except Exception:
            messages.error(request, 'This bus cannot be deleted because it has operational history.')
        return redirect('bus_list')
    return render(request, 'confirm_delete.html', {'object': bus, 'title': 'Delete Bus'})


@role_required('ADMIN', 'OPERATOR')
def driver_list(request):
    queryset = _operator_queryset(request, Driver.objects.select_related('user', 'operator', 'assigned_bus', 'assigned_route'))
    search = request.GET.get('q', '').strip()
    if search:
        queryset = queryset.filter(Q(user__first_name__icontains=search) | Q(user__last_name__icontains=search) | Q(license_number__icontains=search))
    drivers = Paginator(queryset.order_by('license_number'), 12).get_page(request.GET.get('page'))
    return render(request, 'drivers/driver_list.html', {'drivers': drivers, 'search': search})


@role_required('ADMIN', 'OPERATOR')
def driver_create(request):
    form = DriverCreateForm(request.POST or None)
    form.fields['assigned_bus'].queryset = Bus.objects.all()
    form.fields['assigned_route'].queryset = Route.objects.all()
    if get_role(request.user) == 'OPERATOR':
        operator = getattr(request.user, 'operator_profile', None)
        if operator is None:
            messages.error(request, 'No transport operator account is linked to this user.')
            return redirect('driver_list')
        form.fields['operator'].queryset = TransportOperator.objects.filter(pk=operator.pk)
        form.fields['operator'].initial = operator
        form.fields['operator'].widget = form.fields['operator'].hidden_widget()
        form.fields['assigned_bus'].queryset = Bus.objects.filter(operator=operator)
        form.fields['assigned_route'].queryset = Route.objects.filter(operator=operator)
    if request.method == 'POST' and form.is_valid():
        operator = form.cleaned_data['operator']
        with transaction.atomic():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
            )
            profile, _ = UserProfile.objects.get_or_create(user=user)
            profile.role = 'DRIVER'
            profile.phone_number = form.cleaned_data['phone_number']
            profile.save()
            Driver.objects.create(
                user=user,
                operator=operator,
                license_number=form.cleaned_data['license_number'],
                license_expiry_date=form.cleaned_data['license_expiry_date'],
                phone_number=form.cleaned_data['phone_number'],
                assigned_bus=form.cleaned_data['assigned_bus'],
                assigned_route=form.cleaned_data['assigned_route'],
            )
        messages.success(request, 'Driver registered successfully.')
        return redirect('driver_list')
    return render(request, 'generic_form.html', {'form': form, 'title': 'Register Driver'})


def route_list(request):
    role = get_role(request.user)
    queryset = Route.objects.filter(is_active=True).select_related('operator').prefetch_related('route_stops__bus_stop')
    if role == 'OPERATOR':
        queryset = queryset.filter(operator__user=request.user)
    search = request.GET.get('q', '').strip()
    if search:
        queryset = queryset.filter(Q(route_code__icontains=search) | Q(name__icontains=search) | Q(origin__icontains=search) | Q(destination__icontains=search))
    routes = Paginator(queryset.order_by('route_code'), 12).get_page(request.GET.get('page'))
    return render(request, 'routes/route_list.html', {
        'routes': routes,
        'search': search,
        'can_manage': role in ('ADMIN', 'OPERATOR'),
    })


@role_required('ADMIN', 'OPERATOR')
def route_create(request):
    form = RouteForm(request.POST or None)
    if get_role(request.user) == 'OPERATOR':
        form.fields['operator'].queryset = TransportOperator.objects.filter(user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Route created successfully.')
        return redirect('route_list')
    return render(request, 'generic_form.html', {'form': form, 'title': 'Create Route'})


@role_required('ADMIN', 'OPERATOR')
def route_stops(request, pk):
    route = get_object_or_404(_operator_queryset(request, Route.objects.all()), pk=pk)
    form = RouteStopForm(request.POST or None)
    form.fields['bus_stop'].queryset = BusStop.objects.filter(is_active=True)
    if request.method == 'POST' and form.is_valid():
        route_stop = form.save(commit=False)
        route_stop.route = route
        route_stop.save()
        messages.success(request, 'Stop added to this route.')
        return redirect('route_stops', pk=route.pk)
    return render(request, 'routes/route_stops.html', {
        'route': route,
        'route_stops': route.route_stops.select_related('bus_stop').order_by(
            'direction',
            'stop_order',
        ),
        'form': form,
    })


@require_POST
@role_required('ADMIN', 'OPERATOR')
def route_stop_delete(request, pk, stop_pk):
    route = get_object_or_404(_operator_queryset(request, Route.objects.all()), pk=pk)
    route_stop = get_object_or_404(RouteStop, pk=stop_pk, route=route)
    route_stop.delete()
    messages.success(request, 'Stop removed from this route.')
    return redirect('route_stops', pk=route.pk)


@role_required('ADMIN', 'OPERATOR')
def schedule_list(request):
    queryset = Schedule.objects.select_related('route', 'bus').order_by(
        'route__route_code',
        'weekday',
        'departure_time',
    )
    if get_role(request.user) == 'OPERATOR':
        queryset = queryset.filter(route__operator__user=request.user)
    schedules = Paginator(queryset, 20).get_page(request.GET.get('page'))
    return render(request, 'generic_list.html', {
        'title': 'Schedules',
        'object_list': schedules,
        'create_url_name': 'schedule_create',
        'item_label': 'Schedule',
    })


@role_required('ADMIN', 'OPERATOR')
def schedule_create(request):
    form = ScheduleForm(request.POST or None)
    if get_role(request.user) == 'OPERATOR':
        operator = getattr(request.user, 'operator_profile', None)
        form.fields['route'].queryset = Route.objects.filter(operator=operator)
        form.fields['bus'].queryset = Bus.objects.filter(operator=operator)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Schedule saved.')
        return redirect('schedule_list')
    return render(request, 'generic_form.html', {'form': form, 'title': 'Create Schedule'})


@role_required('ADMIN', 'OPERATOR')
def fare_list(request):
    queryset = Fare.objects.select_related('route').order_by(
        'route__route_code',
        'fare_type',
    )
    if get_role(request.user) == 'OPERATOR':
        queryset = queryset.filter(route__operator__user=request.user)
    fares = Paginator(queryset, 20).get_page(request.GET.get('page'))
    return render(request, 'generic_list.html', {
        'title': 'Verified fares',
        'object_list': fares,
        'create_url_name': 'fare_create',
        'item_label': 'Fare',
    })


@role_required('ADMIN', 'OPERATOR')
def fare_create(request):
    form = FareForm(request.POST or None)
    if get_role(request.user) == 'OPERATOR':
        operator = getattr(request.user, 'operator_profile', None)
        form.fields['route'].queryset = Route.objects.filter(operator=operator)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Fare saved. Unverified fares must not be presented as published fares.')
        return redirect('fare_list')
    return render(request, 'generic_form.html', {'form': form, 'title': 'Create Fare'})


def stop_list(request):
    search = request.GET.get('q', '').strip()
    queryset = BusStop.objects.filter(
        is_active=True,
        latitude__gte=TRANSIT_BOUNDS[0],
        latitude__lte=TRANSIT_BOUNDS[1],
        longitude__gte=TRANSIT_BOUNDS[2],
        longitude__lte=TRANSIT_BOUNDS[3],
    )
    if search:
        queryset = queryset.filter(Q(name__icontains=search) | Q(address__icontains=search))
    stops = Paginator(queryset.order_by('name'), 12).get_page(request.GET.get('page'))
    return render(request, 'routes/stop_list.html', {
        'stops': stops,
        'search': search,
        'can_manage': get_role(request.user) in ('ADMIN', 'OPERATOR'),
    })


@role_required('ADMIN', 'OPERATOR')
def stop_create(request):
    form = BusStopForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Bus stop created successfully.')
        return redirect('stop_list')
    return render(request, 'generic_form.html', {'form': form, 'title': 'Create Bus Stop'})


@role_required('ADMIN', 'OPERATOR')
def route_edit(request, pk):
    route = get_object_or_404(_operator_queryset(request, Route.objects.all()), pk=pk)
    form = RouteForm(request.POST or None, instance=route)
    if get_role(request.user) == 'OPERATOR':
        form.fields['operator'].queryset = TransportOperator.objects.filter(user=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Route updated successfully.')
        return redirect('route_list')
    return render(request, 'generic_form.html', {'form': form, 'title': 'Edit Route'})


@role_required('ADMIN', 'OPERATOR')
def route_delete(request, pk):
    route = get_object_or_404(_operator_queryset(request, Route.objects.all()), pk=pk)
    if request.method == 'POST':
        try:
            route.delete()
            messages.success(request, 'Route deleted successfully.')
        except Exception:
            messages.error(request, 'This route cannot be deleted because it has operational history.')
        return redirect('route_list')
    return render(request, 'confirm_delete.html', {'object': route, 'title': 'Delete Route'})


@role_required('ADMIN', 'OPERATOR')
def stop_edit(request, pk):
    stop = get_object_or_404(BusStop, pk=pk)
    form = BusStopForm(request.POST or None, instance=stop)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Bus stop updated successfully.')
        return redirect('stop_list')
    return render(request, 'generic_form.html', {'form': form, 'title': 'Edit Bus Stop'})


@role_required('ADMIN', 'OPERATOR')
def stop_delete(request, pk):
    stop = get_object_or_404(BusStop, pk=pk)
    if request.method == 'POST':
        try:
            stop.delete()
            messages.success(request, 'Bus stop deleted successfully.')
        except Exception:
            messages.error(request, 'This bus stop cannot be deleted because it is used by routes or saved history.')
        return redirect('stop_list')
    return render(request, 'confirm_delete.html', {'object': stop, 'title': 'Delete Bus Stop'})


@role_required('ADMIN', 'OPERATOR')
def driver_edit(request, pk):
    driver = get_object_or_404(_operator_queryset(request, Driver.objects.all()), pk=pk)
    form = DriverForm(request.POST or None, instance=driver)
    if get_role(request.user) == 'OPERATOR':
        form.fields['operator'].queryset = TransportOperator.objects.filter(user=request.user)
    if request.method == 'POST' and form.is_valid():
        driver = form.save()
        profile, _ = UserProfile.objects.get_or_create(user=driver.user)
        profile.role = 'DRIVER'
        profile.phone_number = driver.phone_number
        profile.save()
        messages.success(request, 'Driver updated successfully.')
        return redirect('driver_list')
    return render(request, 'generic_form.html', {'form': form, 'title': 'Edit Driver'})


@role_required('ADMIN', 'OPERATOR')
def driver_delete(request, pk):
    driver = get_object_or_404(_operator_queryset(request, Driver.objects.all()), pk=pk)
    if request.method == 'POST':
        try:
            driver.delete()
            messages.success(request, 'Driver deleted successfully.')
        except Exception:
            messages.error(request, 'This driver cannot be deleted because trip history is linked to the account.')
        return redirect('driver_list')
    return render(request, 'confirm_delete.html', {'object': driver, 'title': 'Delete Driver'})


@role_required('ADMIN', 'OPERATOR')
def trip_list(request):
    queryset = Trip.objects.select_related('bus', 'driver', 'route').order_by('-created_at')
    if get_role(request.user) == 'OPERATOR':
        queryset = queryset.filter(bus__operator__user=request.user)
    trips = Paginator(queryset, 15).get_page(request.GET.get('page'))
    return render(request, 'tracking/trip_list.html', {'trips': trips})


@role_required('ADMIN', 'OPERATOR')
def trip_create(request):
    form = TripForm(request.POST or None)
    if get_role(request.user) == 'OPERATOR':
        operator = getattr(request.user, 'operator_profile', None)
        form.fields['bus'].queryset = Bus.objects.filter(operator=operator)
        form.fields['driver'].queryset = Driver.objects.filter(operator=operator)
        form.fields['route'].queryset = Route.objects.filter(operator=operator)
    if request.method == 'POST' and form.is_valid():
        trip = form.save(commit=False)
        if Trip.objects.filter(bus=trip.bus, status='IN_PROGRESS').exists():
            form.add_error('bus', 'This bus already has an active trip.')
        elif Trip.objects.filter(driver=trip.driver, status='IN_PROGRESS').exists():
            form.add_error('driver', 'This driver already has an active trip.')
        else:
            form.save()
            messages.success(request, 'Trip created successfully.')
            return redirect('trip_list')
    return render(request, 'generic_form.html', {'form': form, 'title': 'Create Trip'})


def _approved_seat_totals(trip_ids):
    return {
        row['trip_id']: row['total']
        for row in SeatReservation.objects.filter(
            trip_id__in=trip_ids,
            status='APPROVED',
        ).values('trip_id').annotate(total=Sum('approved_passengers'))
    }


def _add_trip_seat_availability(trips):
    trips = list(trips)
    if not trips:
        return trips
    approved_by_trip = _approved_seat_totals([trip.id for trip in trips])
    for trip in trips:
        trip.seats_remaining = max(
            0,
            trip.bus.capacity - approved_by_trip.get(trip.id, 0),
        )
    return trips


@role_required('DRIVER')
def driver_dashboard(request):
    driver = getattr(request.user, 'driver_profile', None)
    if driver is None:
        messages.error(request, 'No driver profile is linked to this account.')
        return redirect('home')
    active_trip = Trip.objects.filter(driver=driver, status='IN_PROGRESS').select_related('bus', 'route').first()
    history = Trip.objects.filter(driver=driver).order_by('-created_at')[:10]
    scheduled_trips = _add_trip_seat_availability(Trip.objects.filter(
        driver=driver,
        status='SCHEDULED',
    ).select_related('bus', 'route').order_by('scheduled_for', 'created_at'))
    boarding_reservations = SeatReservation.objects.filter(
        trip__driver=driver,
        trip__status__in=['SCHEDULED', 'IN_PROGRESS'],
        status__in=['PENDING', 'APPROVED'],
    ).select_related('passenger', 'trip__bus', 'trip__route', 'boarding_stop', 'destination_stop')
    boarding_reservations = list(boarding_reservations)
    approved_by_trip = _approved_seat_totals({reservation.trip_id for reservation in boarding_reservations})
    seats_left_by_trip = {
        reservation.trip_id: max(
            0,
            reservation.trip.bus.capacity - approved_by_trip.get(reservation.trip_id, 0),
        )
        for reservation in boarding_reservations
    }
    for reservation in boarding_reservations:
        reservation.seats_left = seats_left_by_trip[reservation.trip_id]
        reservation.approvable_passengers = min(
            reservation.requested_passengers,
            reservation.seats_left,
        )
    return render(request, 'drivers/driver_dashboard.html', {
        'driver': driver,
        'active_trip': active_trip,
        'trip_history': history,
        'scheduled_trips': scheduled_trips,
        'boarding_reservations': boarding_reservations,
        'seats_left_by_trip': seats_left_by_trip,
    })


@require_POST
@role_required('DRIVER')
def start_trip(request, pk):
    driver = getattr(request.user, 'driver_profile', None)
    trip = get_object_or_404(Trip, pk=pk, driver=driver)
    if trip.status == 'IN_PROGRESS':
        messages.info(request, 'This trip is already active.')
    elif trip.status in ('COMPLETED', 'CANCELLED'):
        messages.error(request, 'A completed or cancelled trip cannot be started.')
    elif Trip.objects.filter(driver=driver, status='IN_PROGRESS').exclude(pk=trip.pk).exists():
        messages.error(request, 'You already have an active trip.')
    elif Trip.objects.filter(bus=trip.bus, status='IN_PROGRESS').exclude(pk=trip.pk).exists():
        messages.error(request, 'This bus already has an active trip.')
    else:
        trip.status = 'IN_PROGRESS'
        trip.started_at = timezone.now()
        trip.save(update_fields=['status', 'started_at'])
        driver.status = 'ON_TRIP'
        driver.save(update_fields=['status'])
        messages.success(request, 'Trip started.')
    return redirect('driver_dashboard')


@require_POST
@role_required('DRIVER')
def end_trip(request, pk):
    driver = getattr(request.user, 'driver_profile', None)
    trip = get_object_or_404(Trip, pk=pk, driver=driver, status='IN_PROGRESS')
    trip.status = 'COMPLETED'
    trip.ended_at = timezone.now()
    trip.save(update_fields=['status', 'ended_at'])
    driver.status = 'AVAILABLE'
    driver.save(update_fields=['status'])
    messages.success(request, 'Trip ended successfully.')
    return redirect('driver_dashboard')


@require_POST
@role_required('DRIVER')
def update_location(request, pk):
    driver = getattr(request.user, 'driver_profile', None)
    trip = get_object_or_404(Trip, pk=pk, driver=driver, status='IN_PROGRESS')
    form = BusLocationForm(request.POST)
    if form.is_valid():
        location = form.save(commit=False)
        latitude = float(location.latitude)
        longitude = float(location.longitude)
        if not (TRANSIT_BOUNDS[0] <= latitude <= TRANSIT_BOUNDS[1]
                and TRANSIT_BOUNDS[2] <= longitude <= TRANSIT_BOUNDS[3]):
            return JsonResponse(
                {'error': 'GPS coordinates must be within the published transit area.'},
                status=400,
            )
        if location.speed_kmh is not None and not 0 <= location.speed_kmh <= 160:
            return JsonResponse({'error': 'Speed must be between 0 and 160 km/h.'}, status=400)
        if location.heading_degrees is not None and not 0 <= location.heading_degrees < 360:
            return JsonResponse({'error': 'Heading must be between 0 and 359.99 degrees.'}, status=400)
        if location.accuracy_meters is not None and not 0 < location.accuracy_meters <= 500:
            return JsonResponse({'error': 'GPS accuracy must be between 0 and 500 metres.'}, status=400)
        location.trip = trip
        location.recorded_at = timezone.now()
        location.save()
        from asgiref.sync import async_to_sync
        from channels.layers import get_channel_layer
        async_to_sync(get_channel_layer().group_send)(
            'kigali_bus_tracking',
            {
                'type': 'bus.location',
                'payload': {
                    'type': 'bus.location',
                    'trip_id': trip.id,
                    'bus': trip.bus.registration_number,
                    'route': trip.route.route_code,
                    'direction': trip.direction,
                    'latitude': float(location.latitude),
                    'longitude': float(location.longitude),
                    'speed_kmh': float(location.speed_kmh) if location.speed_kmh is not None else None,
                    'accuracy_meters': float(location.accuracy_meters) if location.accuracy_meters is not None else None,
                    'recorded_at': location.recorded_at.isoformat(),
                },
            },
        )
        return JsonResponse({
            'success': True,
            'recorded_at': location.recorded_at.isoformat(),
        })
    return JsonResponse({'error': 'Invalid GPS update.', 'fields': form.errors}, status=400)


def haversine_meters(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(radians, [float(lat1), float(lon1), float(lat2), float(lon2)])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 6371000 * 2 * asin(sqrt(a))


def live_tracking(request):
    active_trips = Trip.objects.filter(status='IN_PROGRESS').select_related('bus', 'driver', 'route')
    return render(request, 'tracking/live_tracking.html', {'active_trips': active_trips})


def route_map_data(request):
    city_stops = BusStop.objects.filter(
        is_active=True,
        latitude__gte=TRANSIT_BOUNDS[0],
        latitude__lte=TRANSIT_BOUNDS[1],
        longitude__gte=TRANSIT_BOUNDS[2],
        longitude__lte=TRANSIT_BOUNDS[3],
    )
    stops = [{
        'id': stop.id,
        'name': stop.name,
        'address': stop.address,
        'latitude': float(stop.latitude),
        'longitude': float(stop.longitude),
    } for stop in city_stops.order_by('name')]
    routes = []
    for route in Route.objects.filter(is_active=True).select_related('operator').prefetch_related('route_stops__bus_stop').order_by('route_code'):
        for direction in ('OUTBOUND', 'INBOUND'):
            route_stops = [
                item.bus_stop
                for item in route.route_stops.filter(direction=direction).order_by('stop_order')
                if item.bus_stop.is_active
            ]
            geometry = []
            if route.geometry_geojson:
                try:
                    shape = json.loads(route.geometry_geojson)
                    coordinates = shape.get('coordinates', [])
                    stride = max(1, (len(coordinates) + 499) // 500)
                    geometry = [
                        [float(coordinates[index][1]), float(coordinates[index][0])]
                        for index in range(0, len(coordinates), stride)
                    ]
                    if coordinates and geometry[-1] != [
                        float(coordinates[-1][1]),
                        float(coordinates[-1][0]),
                    ]:
                        geometry.append([
                            float(coordinates[-1][1]),
                            float(coordinates[-1][0]),
                        ])
                except (AttributeError, IndexError, TypeError, ValueError, json.JSONDecodeError):
                    geometry = []
            if route_stops or geometry:
                routes.append({
                    'id': route.id,
                    'code': route.route_code,
                    'direction': direction,
                    'name': route.name,
                    'origin': route.origin,
                    'destination': route.destination,
                    'geometry': geometry,
                    'reported_distance_km': (
                        float(route.reported_distance_km)
                        if route.reported_distance_km is not None
                        else None
                    ),
                    'source_url': route.source_url,
                    'source_is_validated': route.source_is_validated,
                    'stops': [{
                        'name': stop.name,
                        'latitude': float(stop.latitude),
                        'longitude': float(stop.longitude),
                    } for stop in route_stops],
                })
    return JsonResponse({'stops': stops, 'routes': routes})


def _kigali_stops():
    return BusStop.objects.filter(
        is_active=True,
        latitude__gte=TRANSIT_BOUNDS[0],
        latitude__lte=TRANSIT_BOUNDS[1],
        longitude__gte=TRANSIT_BOUNDS[2],
        longitude__lte=TRANSIT_BOUNDS[3],
    )


def _serialize_stop(stop):
    return {
        'id': stop.id,
        'name': stop.name,
        'address': stop.address,
        'latitude': float(stop.latitude),
        'longitude': float(stop.longitude),
    }


@require_GET
def api_stops(request):
    query = request.GET.get('q', '').strip()
    if len(query) > 120:
        return JsonResponse({'error': 'Search text must be 120 characters or fewer.'}, status=400)

    cache_key = 'api-kigali-stops:' + hashlib.sha256(query.casefold().encode('utf-8')).hexdigest()
    cached = cache.get(cache_key)
    if cached is not None:
        return JsonResponse(cached)

    stops = _kigali_stops()
    if query:
        stops = stops.filter(Q(name__icontains=query) | Q(address__icontains=query))
    result = {
        'stops': [_serialize_stop(stop) for stop in stops.order_by('name')],
        'source': 'OpenStreetMap-mapped stops and operator records',
        'schedule_available': False,
    }
    cache.set(cache_key, result, timeout=60 * 5)
    return JsonResponse(result)


@require_GET
def api_routes(request):
    query = request.GET.get('q', '').strip()
    corridor = request.GET.get('corridor', '').strip()
    origin = request.GET.get('origin', '').strip()
    destination = request.GET.get('destination', '').strip()
    if any(len(value) > 120 for value in (query, corridor, origin, destination)):
        return JsonResponse({'error': 'Route filters must be 120 characters or fewer.'}, status=400)

    cache_key = 'api-kigali-routes:' + hashlib.sha256(
        '\0'.join(value.casefold() for value in (query, corridor, origin, destination)).encode('utf-8'),
    ).hexdigest()
    cached = cache.get(cache_key)
    if cached is not None:
        return JsonResponse(cached)

    routes = Route.objects.filter(is_active=True).select_related('operator').prefetch_related(
        'route_stops__bus_stop',
    ).order_by('route_code')
    if query:
        routes = routes.filter(
            Q(route_code__icontains=query)
            | Q(name__icontains=query)
            | Q(origin__icontains=query)
            | Q(destination__icontains=query)
        )
    if corridor:
        routes = routes.filter(
            Q(name__icontains=corridor)
            | Q(origin__icontains=corridor)
            | Q(destination__icontains=corridor)
            | Q(route_stops__bus_stop__name__icontains=corridor)
        ).distinct()

    stop_ids = {}
    for label in (origin, destination):
        if label:
            if label.isdecimal():
                stop_ids[label] = int(label)
            else:
                stop_ids[label] = None

    results = []
    for route in routes:
        ordered_stops = [
            item.bus_stop
            for item in route.route_stops.filter(direction='OUTBOUND').select_related(
                'bus_stop',
            ).order_by('stop_order')
            if item.bus_stop.is_active
            and TRANSIT_BOUNDS[0] <= float(item.bus_stop.latitude) <= TRANSIT_BOUNDS[1]
            and TRANSIT_BOUNDS[2] <= float(item.bus_stop.longitude) <= TRANSIT_BOUNDS[3]
        ]
        if not ordered_stops:
            continue

        def find_stop_index(value):
            requested_id = stop_ids[value]
            for index, stop in enumerate(ordered_stops):
                if requested_id is not None and stop.id == requested_id:
                    return index
                if requested_id is None and (
                    value.casefold() == stop.name.casefold()
                    or value.casefold() in stop.name.casefold()
                ):
                    return index
            return None

        if origin and destination:
            origin_index = find_stop_index(origin)
            destination_index = find_stop_index(destination)
            if (
                origin_index is None
                or destination_index is None
                or origin_index >= destination_index
            ):
                continue
        elif origin and find_stop_index(origin) is None:
            continue
        elif destination and find_stop_index(destination) is None:
            continue

        results.append({
            'id': route.id,
            'code': route.route_code,
            'name': route.name,
            'origin': route.origin,
            'destination': route.destination,
            'operator': route.operator.name,
            'stops': [_serialize_stop(stop) for stop in ordered_stops],
            'schedule_available': False,
            'data_type': 'operator-published route record',
        })

    result = {
        'routes': results,
        'source': 'operator-published route records',
        'live_estimates_included': False,
    }
    cache.set(cache_key, result, timeout=60 * 5)
    return JsonResponse(result)


def _coordinate_parameter(request, name, minimum, maximum):
    try:
        value = float(request.GET[name])
    except (KeyError, TypeError, ValueError):
        raise ValueError(f'Provide a valid {name.replace("_", " ")}.')
    if not minimum <= value <= maximum:
        raise ValueError(f'{name.replace("_", " ").capitalize()} is outside the published transit area.')
    return value


@require_GET
def route_geometry(request):
    try:
        origin_lat = _coordinate_parameter(request, 'origin_lat', TRANSIT_BOUNDS[0], TRANSIT_BOUNDS[1])
        origin_lon = _coordinate_parameter(request, 'origin_lon', TRANSIT_BOUNDS[2], TRANSIT_BOUNDS[3])
        destination_lat = _coordinate_parameter(request, 'destination_lat', TRANSIT_BOUNDS[0], TRANSIT_BOUNDS[1])
        destination_lon = _coordinate_parameter(request, 'destination_lon', TRANSIT_BOUNDS[2], TRANSIT_BOUNDS[3])
    except ValueError as error:
        return JsonResponse({'error': str(error)}, status=400)

    if haversine_meters(origin_lat, origin_lon, destination_lat, destination_lon) < 20:
        return JsonResponse({'error': 'Choose two different places at least 20 metres apart.'}, status=400)

    cache_key = 'kigali-route-geometry:' + hashlib.sha256(
        f'{origin_lat:.5f},{origin_lon:.5f}:{destination_lat:.5f},{destination_lon:.5f}'.encode('ascii'),
    ).hexdigest()
    cached = cache.get(cache_key)
    if cached is not None:
        return JsonResponse(cached)

    coordinates = [
        [origin_lat, origin_lon],
        [destination_lat, destination_lon],
    ]
    distance_meters = haversine_meters(
        origin_lat, origin_lon, destination_lat, destination_lon,
    )
    fallback = {
        'coordinates': coordinates,
        'distance_km': round(distance_meters / 1000, 2),
        'duration_minutes': max(1, round(distance_meters / 1000 / 20 * 60)),
        'source': 'straight-line estimate',
        'road_routed': False,
        'notice': 'Road routing is unavailable. This straight-line estimate is not a published bus route.',
    }

    parameters = urlencode({'overview': 'full', 'geometries': 'geojson', 'steps': 'false'})
    osrm_url = (
        'https://router.project-osrm.org/route/v1/driving/'
        f'{origin_lon},{origin_lat};{destination_lon},{destination_lat}?{parameters}'
    )
    try:
        with urlopen(Request(osrm_url, headers={'User-Agent': 'BusTrackRwanda/1.0'}), timeout=5) as response:
            data = json.loads(response.read().decode('utf-8'))
        route = data['routes'][0]
        road_coordinates = route['geometry']['coordinates']
        if data.get('code') != 'Ok' or not road_coordinates:
            raise ValueError('Road routing returned no path.')
        result = {
            'coordinates': [[float(lat), float(lon)] for lon, lat in road_coordinates],
            'distance_km': round(float(route['distance']) / 1000, 2),
            'duration_minutes': max(1, round(float(route['duration']) / 60)),
            'source': 'OpenStreetMap road network via OSRM',
            'road_routed': True,
            'notice': 'Road preview only — this is not a published bus route or timetable.',
        }
        cache.set(cache_key, result, timeout=60 * 15)
        return JsonResponse(result)
    except (
        HTTPError,
        URLError,
        TimeoutError,
        json.JSONDecodeError,
        KeyError,
        IndexError,
        TypeError,
        ValueError,
    ):
        cache.set(cache_key, fallback, timeout=60 * 2)
        return JsonResponse(fallback)


@require_GET
def commuter_context(request):
    cache_key = 'kigali-commuter-context'
    cached = cache.get(cache_key)
    if cached is not None:
        return JsonResponse(cached)

    weather_url = 'https://api.open-meteo.com/v1/forecast?' + urlencode({
        'latitude': -1.9441,
        'longitude': 30.0619,
        'current': 'temperature_2m,precipitation,weather_code,wind_speed_10m',
        'timezone': 'Africa/Kigali',
    })
    try:
        with urlopen(Request(weather_url, headers={'User-Agent': 'BusTrackRwanda/1.0'}), timeout=5) as response:
            data = json.loads(response.read().decode('utf-8'))
        current = data['current']
        result = {
            'available': True,
            'source': 'Open-Meteo',
            'location': 'Kigali',
            'observed_at': current['time'],
            'temperature_c': float(current['temperature_2m']),
            'precipitation_mm': float(current['precipitation']),
            'weather_code': int(current['weather_code']),
            'wind_speed_kmh': float(current['wind_speed_10m']),
        }
        cache.set(cache_key, result, timeout=60 * 15)
        return JsonResponse(result)
    except (
        HTTPError,
        URLError,
        TimeoutError,
        json.JSONDecodeError,
        KeyError,
        TypeError,
        ValueError,
    ):
        return JsonResponse({
            'available': False,
            'source': 'offline',
            'location': 'Kigali',
            'message': 'Weather data is temporarily unavailable. Please check local conditions.',
        })


def journey_planner(request):
    stops = BusStop.objects.filter(
        is_active=True,
        latitude__gte=TRANSIT_BOUNDS[0],
        latitude__lte=TRANSIT_BOUNDS[1],
        longitude__gte=TRANSIT_BOUNDS[2],
        longitude__lte=TRANSIT_BOUNDS[3],
    ).order_by('name')
    return render(request, 'tracking/journey_planner.html', {
        'stops': stops,
        'destination_stop': request.GET.get('destination', ''),
    })


def _inbound_direct_journey_options(origin_lat, origin_lon, destination_lat, destination_lon, destination_label):
    routes = Route.objects.filter(
        is_active=True,
        route_stops__direction='INBOUND',
    ).distinct().prefetch_related('route_stops__bus_stop')
    options = []
    now = timezone.now()
    for route in routes:
        ordered_stops = [
            item.bus_stop
            for item in route.route_stops.filter(
                direction='INBOUND',
                bus_stop__is_active=True,
                bus_stop__latitude__gte=TRANSIT_BOUNDS[0],
                bus_stop__latitude__lte=TRANSIT_BOUNDS[1],
                bus_stop__longitude__gte=TRANSIT_BOUNDS[2],
                bus_stop__longitude__lte=TRANSIT_BOUNDS[3],
            ).select_related('bus_stop').order_by('stop_order')
        ]
        if len(ordered_stops) < 2:
            continue
        destination_index = min(
            range(len(ordered_stops)),
            key=lambda index: haversine_meters(
                destination_lat,
                destination_lon,
                ordered_stops[index].latitude,
                ordered_stops[index].longitude,
            ),
        )
        if destination_index < 1:
            continue
        destination_stop = ordered_stops[destination_index]
        destination_walk = haversine_meters(
            destination_lat,
            destination_lon,
            destination_stop.latitude,
            destination_stop.longitude,
        )
        boarding_candidates = ordered_stops[:destination_index]
        boarding = min(
            boarding_candidates,
            key=lambda stop: haversine_meters(origin_lat, origin_lon, stop.latitude, stop.longitude),
        )
        origin_walk = haversine_meters(
            origin_lat,
            origin_lon,
            boarding.latitude,
            boarding.longitude,
        )
        if origin_walk > 3000 or destination_walk > 3000:
            continue
        boarding_index = ordered_stops.index(boarding)
        path_stops = ordered_stops[boarding_index:destination_index + 1]
        path = [{
            'name': stop.name,
            'latitude': float(stop.latitude),
            'longitude': float(stop.longitude),
        } for stop in path_stops]
        route_distance = sum(
            haversine_meters(first['latitude'], first['longitude'], second['latitude'], second['longitude'])
            for first, second in zip(path, path[1:])
        )
        buses = []
        for trip in Trip.objects.filter(
            route=route,
            direction='INBOUND',
            status='IN_PROGRESS',
        ).select_related('bus'):
            location = trip.locations.order_by('-recorded_at').first()
            age = max(0, int((now - location.recorded_at).total_seconds())) if location else None
            buses.append({
                'bus': trip.bus.registration_number,
                'status': (
                    'Current GPS' if age is not None and age <= 120
                    else 'Stale GPS' if age is not None
                    else 'Location unavailable'
                ),
                'latitude': float(location.latitude) if location else None,
                'longitude': float(location.longitude) if location else None,
                'recorded_at': location.recorded_at.isoformat() if location else None,
                'distance_meters': None,
                'eta_minutes': None,
                'arrival_at': None,
                'eta_basis': None,
            })
        scheduled = []
        for trip in Trip.objects.filter(
            route=route,
            direction='INBOUND',
            status='SCHEDULED',
            scheduled_for__gte=now,
        ).select_related('bus').order_by('scheduled_for')[:10]:
            reserved = SeatReservation.objects.filter(
                trip=trip,
                status='APPROVED',
            ).aggregate(total=Sum('approved_passengers'))['total'] or 0
            scheduled.append({
                'id': trip.id,
                'bus': trip.bus.registration_number,
                'scheduled_for': timezone.localtime(trip.scheduled_for).strftime('%a %d %b, %H:%M'),
                'capacity': trip.bus.capacity,
                'seats_remaining': max(0, trip.bus.capacity - reserved),
            })
        options.append({
            'kind': 'direct',
            'id': route.id,
            'code': route.route_code,
            'direction': 'INBOUND',
            'name': route.name,
            'origin': route.origin,
            'destination': route.destination,
            'boarding_stop': boarding.name,
            'boarding_stop_id': boarding.pk,
            'boarding_stop_latitude': float(boarding.latitude),
            'boarding_stop_longitude': float(boarding.longitude),
            'walking_distance_meters': int(origin_walk),
            'destination_stop': destination_stop.name,
            'destination_stop_id': destination_stop.pk,
            'destination_stop_latitude': float(destination_stop.latitude),
            'destination_stop_longitude': float(destination_stop.longitude),
            'destination_label': destination_label or destination_stop.name,
            'destination_walking_distance_meters': int(destination_walk),
            'path': path,
            'legs': [{
                'code': route.route_code,
                'name': route.name,
                'direction': 'INBOUND',
                'path': path,
            }],
            'buses': buses,
            'scheduled_trips': scheduled,
            'estimated_bus_distance_km': round(route_distance / 1000, 1),
            'estimated_bus_minutes': max(1, int(route_distance / 300 + 0.5)),
            'estimated_walking_minutes': int((origin_walk + destination_walk) / 75 + 0.5),
            'estimate_basis': 'Straight-line stop-to-stop estimate; not road distance or a timetable.',
        })
    return options


def _transfer_journey_options(origin_lat, origin_lon, destination_lat, destination_lon, destination_label):
    routes = Route.objects.filter(is_active=True).prefetch_related(
        'route_stops__bus_stop',
    ).order_by('route_code')
    sequences = []
    for route in routes:
        for direction in ('OUTBOUND', 'INBOUND'):
            stops = [
                item.bus_stop
                for item in route.route_stops.filter(
                    direction=direction,
                    bus_stop__is_active=True,
                    bus_stop__latitude__gte=TRANSIT_BOUNDS[0],
                    bus_stop__latitude__lte=TRANSIT_BOUNDS[1],
                    bus_stop__longitude__gte=TRANSIT_BOUNDS[2],
                    bus_stop__longitude__lte=TRANSIT_BOUNDS[3],
                ).select_related('bus_stop').order_by('stop_order')
            ]
            if len(stops) >= 2:
                sequences.append({
                    'route': route,
                    'direction': direction,
                    'stops': stops,
                    'indexes': {stop.pk: index for index, stop in enumerate(stops)},
                })

    journeys = []
    seen = set()
    for first in sequences:
        first_stops = first['stops']
        for first_end_index in range(1, len(first_stops)):
            transfer_stop = first_stops[first_end_index]
            start_index = min(
                range(first_end_index),
                key=lambda index: haversine_meters(
                    origin_lat,
                    origin_lon,
                    first_stops[index].latitude,
                    first_stops[index].longitude,
                ),
            )
            origin_walk = haversine_meters(
                origin_lat,
                origin_lon,
                first_stops[start_index].latitude,
                first_stops[start_index].longitude,
            )
            if origin_walk > 3000:
                continue

            first_leg_stops = first_stops[start_index:first_end_index + 1]
            for second in sequences:
                if second['route'].pk == first['route'].pk:
                    continue
                second_transfer_index = second['indexes'].get(transfer_stop.pk)
                if second_transfer_index is None or second_transfer_index >= len(second['stops']) - 1:
                    continue
                second_stops = second['stops']
                end_index = min(
                    range(second_transfer_index + 1, len(second_stops)),
                    key=lambda index: haversine_meters(
                        destination_lat,
                        destination_lon,
                        second_stops[index].latitude,
                        second_stops[index].longitude,
                    ),
                )
                destination_walk = haversine_meters(
                    destination_lat,
                    destination_lon,
                    second_stops[end_index].latitude,
                    second_stops[end_index].longitude,
                )
                if destination_walk > 3000:
                    continue

                second_leg_stops = second_stops[second_transfer_index:end_index + 1]
                signature = (
                    first['route'].pk,
                    first['direction'],
                    first_stops[start_index].pk,
                    transfer_stop.pk,
                    second['route'].pk,
                    second['direction'],
                    second_stops[end_index].pk,
                )
                if signature in seen:
                    continue
                seen.add(signature)

                path_stops = first_leg_stops + second_leg_stops[1:]
                route_distance = sum(
                    haversine_meters(a.latitude, a.longitude, b.latitude, b.longitude)
                    for a, b in zip(path_stops, path_stops[1:])
                )
                estimated_bus_minutes = max(1, int(route_distance / 300 + 0.5))
                estimated_walk_minutes = int((origin_walk + destination_walk) / 75 + 0.5)
                first_route = first['route']
                second_route = second['route']

                def serialize_leg(sequence, leg_stops):
                    route = sequence['route']
                    return {
                        'code': route.route_code,
                        'name': route.name,
                        'direction': sequence['direction'],
                        'path': [{
                            'name': stop.name,
                            'latitude': float(stop.latitude),
                            'longitude': float(stop.longitude),
                        } for stop in leg_stops],
                    }

                journeys.append({
                    'kind': 'transfer',
                    'code': f'{first_route.route_code} + {second_route.route_code}',
                    'name': f'Transfer at {transfer_stop.name}',
                    'origin': first_stops[start_index].name,
                    'destination': second_stops[end_index].name,
                    'boarding_stop': first_stops[start_index].name,
                    'boarding_stop_id': first_stops[start_index].pk,
                    'boarding_stop_latitude': float(first_stops[start_index].latitude),
                    'boarding_stop_longitude': float(first_stops[start_index].longitude),
                    'walking_distance_meters': int(origin_walk),
                    'destination_stop': second_stops[end_index].name,
                    'destination_stop_id': second_stops[end_index].pk,
                    'destination_stop_latitude': float(second_stops[end_index].latitude),
                    'destination_stop_longitude': float(second_stops[end_index].longitude),
                    'destination_label': destination_label or second_stops[end_index].name,
                    'destination_walking_distance_meters': int(destination_walk),
                    'transfer_stop': transfer_stop.name,
                    'path': [{
                        'name': stop.name,
                        'latitude': float(stop.latitude),
                        'longitude': float(stop.longitude),
                    } for stop in path_stops],
                    'legs': [
                        serialize_leg(first, first_leg_stops),
                        serialize_leg(second, second_leg_stops),
                    ],
                    'buses': [],
                    'scheduled_trips': [],
                    'estimated_bus_distance_km': round(route_distance / 1000, 1),
                    'estimated_bus_minutes': estimated_bus_minutes,
                    'estimated_walking_minutes': estimated_walk_minutes,
                    'estimate_basis': 'Straight-line stop-to-stop estimate; not road distance or a timetable.',
                })

    journeys.sort(key=lambda item: (
        item['estimated_bus_minutes'] + item['estimated_walking_minutes'],
        item['walking_distance_meters'] + item['destination_walking_distance_meters'],
    ))
    return journeys[:5]


@require_GET
def place_search(request):
    query = request.GET.get('q', '').strip()
    if len(query) < 3 or len(query) > 120:
        return JsonResponse({'error': 'Enter a place name between 3 and 120 characters.'}, status=400)

    cache_key = 'kigali-place-search:' + hashlib.sha256(query.casefold().encode('utf-8')).hexdigest()
    cached = cache.get(cache_key)
    if cached is not None:
        return JsonResponse({'results': cached, 'source': 'OpenStreetMap'})

    def saved_places():
        return [{
            'name': place.name,
            'label': place.address or place.name,
            'latitude': float(place.latitude),
            'longitude': float(place.longitude),
            'category': place.place_type,
            'osm_type': place.osm_type,
            'osm_id': place.osm_id,
        } for place in KigaliArea.objects.filter(
            is_active=True,
        ).filter(
            Q(name__icontains=query) | Q(address__icontains=query),
        ).order_by('name')[:8]]

    if not cache.add('kigali-nominatim-rate-limit', True, timeout=1):
        local_results = saved_places()
        if local_results:
            result = {'results': local_results, 'source': 'saved OpenStreetMap places', 'offline_fallback': True}
            cache.set(cache_key, local_results, timeout=60 * 60 * 24)
            return JsonResponse(result)
        return JsonResponse(
            {'error': 'Place search is busy. Please wait a moment and try again.'},
            status=429,
        )

    parameters = urlencode({
        'q': query,
        'format': 'jsonv2',
        'limit': 8,
        'countrycodes': 'rw',
        'viewbox': '28.80,-0.95,30.95,-2.95',
        'bounded': 1,
        'addressdetails': 1,
    })
    request_url = f'https://nominatim.openstreetmap.org/search?{parameters}'
    osm_request = Request(
        request_url,
        headers={
            'User-Agent': 'BusTrackRwanda/1.0 (https://github.com/josuebigira-code/Real-Time-Bus-Location-Tracking-System)',
            'Accept-Language': 'en',
        },
    )
    try:
        with urlopen(osm_request, timeout=6) as response:
            places = json.loads(response.read().decode('utf-8'))
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError):
        local_results = saved_places()
        if local_results:
            cache.set(cache_key, local_results, timeout=60 * 60 * 24)
            return JsonResponse({
                'results': local_results,
                'source': 'saved OpenStreetMap places',
                'offline_fallback': True,
            })
        return JsonResponse(
            {'error': 'OpenStreetMap place search is temporarily unavailable. Please try again.'},
            status=502,
        )

    results = []
    for place in places:
        try:
            latitude = float(place['lat'])
            longitude = float(place['lon'])
        except (KeyError, TypeError, ValueError):
            continue
        if not (TRANSIT_BOUNDS[0] <= latitude <= TRANSIT_BOUNDS[1]
                and TRANSIT_BOUNDS[2] <= longitude <= TRANSIT_BOUNDS[3]):
            continue
        results.append({
            'name': place.get('name') or place.get('display_name', '').split(',')[0],
            'label': place.get('display_name', ''),
            'latitude': latitude,
            'longitude': longitude,
            'category': place.get('type', ''),
            'osm_type': place.get('osm_type', ''),
            'osm_id': str(place.get('osm_id', '')),
        })

    result_names = {place['name'].casefold() for place in results}
    for place in saved_places():
        if place['name'].casefold() not in result_names:
            results.append(place)
            result_names.add(place['name'].casefold())

    with transaction.atomic():
        for place in results:
            if not place['osm_type'] or not place['osm_id']:
                continue
            KigaliArea.objects.update_or_create(
                osm_type=place['osm_type'],
                osm_id=place['osm_id'],
                defaults={
                    'name': place['name'][:180],
                    'address': place['label'][:500],
                    'latitude': place['latitude'],
                    'longitude': place['longitude'],
                    'place_type': place['category'][:60],
                    'is_active': True,
                },
            )

    cache.set(cache_key, results, timeout=60 * 60 * 24)
    return JsonResponse({'results': results, 'source': 'OpenStreetMap'})


def journey_options(request):
    try:
        origin_lat = float(request.GET['origin_lat'])
        origin_lon = float(request.GET['origin_lon'])
    except (KeyError, TypeError, ValueError):
        return JsonResponse({'error': 'Choose a destination and share or select your starting location.'}, status=400)

    if not (TRANSIT_BOUNDS[0] <= origin_lat <= TRANSIT_BOUNDS[1]
            and TRANSIT_BOUNDS[2] <= origin_lon <= TRANSIT_BOUNDS[3]):
        return JsonResponse({'error': 'Starting point must be within the published Rwanda transit area.'}, status=400)

    destination_id = request.GET.get('destination', '').strip()
    destination_stop = None
    try:
        if destination_id:
            destination_stop = get_object_or_404(
                BusStop.objects.filter(
                    is_active=True,
                    latitude__gte=TRANSIT_BOUNDS[0],
                    latitude__lte=TRANSIT_BOUNDS[1],
                    longitude__gte=TRANSIT_BOUNDS[2],
                    longitude__lte=TRANSIT_BOUNDS[3],
                ),
                pk=int(destination_id),
            )
            destination_lat = float(destination_stop.latitude)
            destination_lon = float(destination_stop.longitude)
            destination_label = destination_stop.name
        else:
            destination_lat = float(request.GET['destination_lat'])
            destination_lon = float(request.GET['destination_lon'])
            destination_label = request.GET.get('destination_label', '').strip()[:200]
    except (KeyError, TypeError, ValueError):
        return JsonResponse({'error': 'Choose a destination in the published transit area.'}, status=400)

    if not (TRANSIT_BOUNDS[0] <= destination_lat <= TRANSIT_BOUNDS[1]
            and TRANSIT_BOUNDS[2] <= destination_lon <= TRANSIT_BOUNDS[3]):
        return JsonResponse({'error': 'Destination must be within the published Rwanda transit area.'}, status=400)

    stops = BusStop.objects.filter(
            is_active=True,
            latitude__gte=TRANSIT_BOUNDS[0],
            latitude__lte=TRANSIT_BOUNDS[1],
            longitude__gte=TRANSIT_BOUNDS[2],
            longitude__lte=TRANSIT_BOUNDS[3],
    )
    result_routes = []
    now = timezone.now()
    routes = Route.objects.filter(
        is_active=True,
    ).distinct().select_related('operator')

    for route in routes:
        ordered_stops = list(
            route.route_stops.filter(
                direction='OUTBOUND',
                bus_stop__in=stops,
            ).select_related('bus_stop').order_by('stop_order')
        )
        if not ordered_stops:
            continue
        destination_index = min(
            range(len(ordered_stops)),
            key=lambda index: haversine_meters(
                destination_lat,
                destination_lon,
                ordered_stops[index].bus_stop.latitude,
                ordered_stops[index].bus_stop.longitude,
            ),
        )
        destination_item = ordered_stops[destination_index]
        destination_walk_distance = haversine_meters(
            destination_lat,
            destination_lon,
            destination_item.bus_stop.latitude,
            destination_item.bus_stop.longitude,
        )
        if destination_walk_distance > 3000 or destination_index == 0:
            continue

        origin_candidates = ordered_stops[:destination_index]
        boarding = min(
            origin_candidates,
            key=lambda item: haversine_meters(
                origin_lat, origin_lon, item.bus_stop.latitude, item.bus_stop.longitude
            ),
        )
        walk_distance = haversine_meters(
            origin_lat, origin_lon, boarding.bus_stop.latitude, boarding.bus_stop.longitude
        )
        if walk_distance > 3000:
            continue

        boarding_index = ordered_stops.index(boarding)
        stop_path = ordered_stops[boarding_index:destination_index + 1]
        bus_options = []
        active_trips = Trip.objects.filter(
            route=route,
            direction='OUTBOUND',
            status='IN_PROGRESS',
        ).select_related('bus')
        for trip in active_trips:
            location = trip.locations.order_by('-recorded_at').first()
            bus_option = {
                'bus': trip.bus.registration_number,
                'status': 'Location unavailable',
                'latitude': None,
                'longitude': None,
                'recorded_at': None,
                'distance_meters': None,
                'eta_minutes': None,
                'arrival_at': None,
                'eta_basis': None,
            }
            if location:
                age = max(0, int((now - location.recorded_at).total_seconds()))
                bus_index = min(
                    range(len(ordered_stops)),
                    key=lambda index: haversine_meters(
                        location.latitude,
                        location.longitude,
                        ordered_stops[index].bus_stop.latitude,
                        ordered_stops[index].bus_stop.longitude,
                    ),
                )
                bus_option.update({
                    'latitude': float(location.latitude),
                    'longitude': float(location.longitude),
                    'recorded_at': location.recorded_at.isoformat(),
                    'status': 'Current GPS' if age <= 120 else 'Stale GPS',
                })
                if age <= 120 and bus_index <= destination_index:
                    remaining = haversine_meters(
                        location.latitude,
                        location.longitude,
                        ordered_stops[bus_index].bus_stop.latitude,
                        ordered_stops[bus_index].bus_stop.longitude,
                    )
                    for index in range(bus_index, destination_index):
                        remaining += haversine_meters(
                            ordered_stops[index].bus_stop.latitude,
                            ordered_stops[index].bus_stop.longitude,
                            ordered_stops[index + 1].bus_stop.latitude,
                            ordered_stops[index + 1].bus_stop.longitude,
                        )
                    speed_kmh = float(location.speed_kmh) if location.speed_kmh and location.speed_kmh > 0 else 18.0
                    eta_minutes = max(1, int((remaining / 1000 / speed_kmh) * 60 + 0.5))
                    bus_option.update({
                        'distance_meters': int(remaining),
                        'eta_minutes': eta_minutes,
                        'arrival_at': (now + timedelta(minutes=eta_minutes)).strftime('%H:%M'),
                        'eta_basis': 'reported speed' if location.speed_kmh and location.speed_kmh > 0 else 'approximate 18 km/h average',
                    })
                elif bus_index > destination_index:
                    bus_option['status'] = 'Bus has passed this stop'
            bus_options.append(bus_option)

        scheduled_trips = []
        upcoming_trips = Trip.objects.filter(
            route=route,
            direction='OUTBOUND',
            status='SCHEDULED',
            scheduled_for__gte=now,
        ).select_related('bus').order_by('scheduled_for')
        for trip in upcoming_trips:
            reserved = SeatReservation.objects.filter(
                trip=trip,
                status='APPROVED',
            ).aggregate(total=Sum('approved_passengers'))['total'] or 0
            scheduled_trips.append({
                'id': trip.id,
                'bus': trip.bus.registration_number,
                'scheduled_for': timezone.localtime(trip.scheduled_for).strftime('%a %d %b, %H:%M'),
                'capacity': trip.bus.capacity,
                'seats_remaining': max(0, trip.bus.capacity - reserved),
            })

        serialized_path = [{
            'name': item.bus_stop.name,
            'latitude': float(item.bus_stop.latitude),
            'longitude': float(item.bus_stop.longitude),
        } for item in stop_path]
        route_distance = sum(
            haversine_meters(first['latitude'], first['longitude'], second['latitude'], second['longitude'])
            for first, second in zip(serialized_path, serialized_path[1:])
        )
        result_routes.append({
            'kind': 'direct',
            'id': route.id,
            'code': route.route_code,
            'direction': 'OUTBOUND',
            'name': route.name,
            'origin': route.origin,
            'destination': route.destination,
            'boarding_stop': boarding.bus_stop.name,
            'boarding_stop_id': boarding.bus_stop_id,
            'boarding_stop_latitude': float(boarding.bus_stop.latitude),
            'boarding_stop_longitude': float(boarding.bus_stop.longitude),
            'walking_distance_meters': int(walk_distance),
            'destination_stop': destination_item.bus_stop.name,
            'destination_stop_id': destination_item.bus_stop_id,
            'destination_stop_latitude': float(destination_item.bus_stop.latitude),
            'destination_stop_longitude': float(destination_item.bus_stop.longitude),
            'destination_label': destination_label or destination_item.bus_stop.name,
            'destination_walking_distance_meters': int(destination_walk_distance),
            'path': serialized_path,
            'legs': [{
                'code': route.route_code,
                'name': route.name,
                'direction': 'OUTBOUND',
                'path': serialized_path,
            }],
            'buses': bus_options,
            'scheduled_trips': scheduled_trips,
            'estimated_bus_distance_km': round(route_distance / 1000, 1),
            'estimated_bus_minutes': max(1, int(route_distance / 300 + 0.5)),
            'estimated_walking_minutes': int((walk_distance + destination_walk_distance) / 75 + 0.5),
            'estimate_basis': 'Straight-line stop-to-stop estimate; not road distance or a timetable.',
        })

    result_routes.extend(_inbound_direct_journey_options(
        origin_lat,
        origin_lon,
        destination_lat,
        destination_lon,
        destination_label,
    ))
    result_routes.extend(_transfer_journey_options(
        origin_lat,
        origin_lon,
        destination_lat,
        destination_lon,
        destination_label,
    ))

    return JsonResponse({
        'destination': destination_label,
        'routes': result_routes,
        'message': '' if result_routes else 'No published bus route is currently recorded near both searched places. Ask an operator to add verified stops and route data; live arrivals require a scheduled or active trip with GPS.',
    })


@require_POST
@login_required
def create_seat_reservation(request):
    try:
        trip_id = int(request.POST['trip'])
        boarding_stop_id = int(request.POST['boarding_stop'])
        destination_stop_id = int(request.POST['destination_stop'])
        requested_passengers = int(request.POST['passengers'])
    except (KeyError, TypeError, ValueError):
        return JsonResponse({'error': 'Choose a scheduled bus and a valid passenger count.'}, status=400)

    if requested_passengers < 1:
        return JsonResponse({'error': 'Passenger count must be at least one.'}, status=400)

    with transaction.atomic():
        trip = get_object_or_404(
            Trip.objects.select_for_update().select_related('bus', 'route'),
            pk=trip_id,
        )
        if trip.status != 'SCHEDULED' or not trip.scheduled_for or trip.scheduled_for <= timezone.now():
            return JsonResponse({'error': 'This trip is no longer available for reservation.'}, status=409)
        if requested_passengers > trip.bus.capacity:
            return JsonResponse({'error': 'Passenger count cannot exceed this bus capacity.'}, status=400)

        route_stops = list(
            trip.route.route_stops.filter(
                direction=trip.direction,
                bus_stop__is_active=True,
            ).order_by('stop_order').values_list('bus_stop_id', flat=True)
        )
        try:
            boarding_index = route_stops.index(boarding_stop_id)
            destination_index = route_stops.index(destination_stop_id)
        except ValueError:
            return JsonResponse({'error': 'Both selected stops must be on this bus route.'}, status=400)
        if boarding_index >= destination_index:
            return JsonResponse({'error': 'The destination must come after the boarding stop on this route.'}, status=400)

        reservation, created = SeatReservation.objects.get_or_create(
            trip=trip,
            passenger=request.user,
            defaults={
                'boarding_stop_id': boarding_stop_id,
                'destination_stop_id': destination_stop_id,
                'requested_passengers': requested_passengers,
            },
        )
        if not created:
            if reservation.status != 'REJECTED':
                return JsonResponse({'error': 'You already have a pending or approved request for this bus.'}, status=409)
            reservation.boarding_stop_id = boarding_stop_id
            reservation.destination_stop_id = destination_stop_id
            reservation.requested_passengers = requested_passengers
            reservation.approved_passengers = 0
            reservation.status = 'PENDING'
            reservation.save(update_fields=[
                'boarding_stop',
                'destination_stop',
                'requested_passengers',
                'approved_passengers',
                'status',
            ])

    return JsonResponse({
        'success': True,
        'message': 'Seat request sent to the driver. Your places are not confirmed until approved.',
    }, status=201)


@require_POST
@role_required('DRIVER')
def update_seat_reservation(request, pk):
    driver = getattr(request.user, 'driver_profile', None)
    if driver is None:
        return JsonResponse({'error': 'No driver profile is linked to this account.'}, status=403)
    action = request.POST.get('action')

    with transaction.atomic():
        reservation = get_object_or_404(
            SeatReservation.objects.select_for_update().select_related('trip__bus'),
            pk=pk,
            trip__driver=driver,
            trip__status__in=['SCHEDULED', 'IN_PROGRESS'],
        )
        if action == 'reject':
            reservation.status = 'REJECTED'
            reservation.approved_passengers = 0
            reservation.save(update_fields=['status', 'approved_passengers'])
            return redirect('driver_dashboard')
        if action != 'approve':
            messages.error(request, 'Choose approve or reject for this passenger request.')
            return redirect('driver_dashboard')

        try:
            approved_passengers = int(request.POST['approved_passengers'])
        except (KeyError, TypeError, ValueError):
            messages.error(request, 'Enter a valid number of approved passengers.')
            return redirect('driver_dashboard')
        if not 1 <= approved_passengers <= reservation.requested_passengers:
            messages.error(request, 'Approved passenger count must be at least one and cannot exceed the request.')
            return redirect('driver_dashboard')

        Trip.objects.select_for_update().get(pk=reservation.trip_id)
        already_approved = SeatReservation.objects.filter(
            trip=reservation.trip,
            status='APPROVED',
        ).exclude(pk=reservation.pk).aggregate(total=Sum('approved_passengers'))['total'] or 0
        if already_approved + approved_passengers > reservation.trip.bus.capacity:
            messages.error(request, 'There are not enough seats remaining for that approval.')
            return redirect('driver_dashboard')

        reservation.status = 'APPROVED'
        reservation.approved_passengers = approved_passengers
        reservation.save(update_fields=['status', 'approved_passengers'])
    messages.success(request, 'Passenger places approved.')
    return redirect('driver_dashboard')


def tracking_data(request):
    now = timezone.now()
    trip_data = []
    stale_seconds = 120
    for trip in Trip.objects.filter(status='IN_PROGRESS').select_related('bus', 'route'):
        location = trip.locations.order_by('-recorded_at').first()
        if location:
            age_seconds = max(0, int((now - location.recorded_at).total_seconds()))
            status = 'Current' if age_seconds <= stale_seconds else 'Stale'
            stops = []
            for route_stop in trip.route.route_stops.filter(
                direction=trip.direction,
            ).select_related('bus_stop').order_by('stop_order'):
                stop = route_stop.bus_stop
                distance = haversine_meters(location.latitude, location.longitude, stop.latitude, stop.longitude)
                speed = float(location.speed_kmh or 20)
                eta_seconds = int(distance / max(speed * 1000 / 3600, 1))
                stops.append({
                    'name': stop.name,
                    'latitude': float(stop.latitude),
                    'longitude': float(stop.longitude),
                    'distance_meters': int(distance),
                    'estimated_minutes': round(eta_seconds / 60),
                })
        else:
            age_seconds = None
            status = 'Unavailable'
            stops = [
                {
                    'name': route_stop.bus_stop.name,
                    'latitude': float(route_stop.bus_stop.latitude),
                    'longitude': float(route_stop.bus_stop.longitude),
                    'distance_meters': None,
                    'estimated_minutes': None,
                }
                for route_stop in trip.route.route_stops.filter(
                    direction=trip.direction,
                ).select_related('bus_stop').order_by('stop_order')
            ]

        trip_data.append({
            'id': trip.id,
            'bus': trip.bus.registration_number,
            'route': trip.route.route_code,
            'direction': trip.direction,
            'latitude': float(location.latitude) if location else None,
            'longitude': float(location.longitude) if location else None,
            'speed_kmh': float(location.speed_kmh) if location and location.speed_kmh is not None else None,
            'recorded_at': location.recorded_at.isoformat() if location else None,
            'age_seconds': age_seconds,
            'status': status,
            'stops': stops,
        })
    return JsonResponse({'trips': trip_data, 'updated_at': now.isoformat()})


@login_required
def commuter_home(request):
    commuter, _ = Commuter.objects.get_or_create(
        user=request.user,
        defaults={'phone_number': getattr(request.user.profile, 'phone_number', None)},
    )
    saved_stops = SavedStop.objects.filter(commuter=commuter).select_related('bus_stop')
    favourite_routes = FavouriteRoute.objects.filter(commuter=commuter).select_related('route')
    seat_reservations = SeatReservation.objects.filter(
        passenger=request.user,
    ).select_related(
        'trip__bus',
        'trip__route',
        'boarding_stop',
        'destination_stop',
    ).order_by('-created_at')
    upcoming_trips = _add_trip_seat_availability(Trip.objects.filter(
        status='SCHEDULED',
        scheduled_for__gte=timezone.now(),
    ).select_related('bus', 'route').order_by('scheduled_for')[:8])
    context = {
        'saved_stops': saved_stops,
        'favourite_routes': favourite_routes,
        'routes': Route.objects.filter(is_active=True).select_related('operator').prefetch_related('bus_stops')[:12],
        'seat_reservations': seat_reservations,
        'upcoming_trips': upcoming_trips,
    }
    return render(request, 'commuters/commuter_home.html', context)


@require_POST
@login_required
def toggle_saved_stop(request, pk):
    commuter, _ = Commuter.objects.get_or_create(user=request.user)
    stop = get_object_or_404(BusStop, pk=pk)
    saved = SavedStop.objects.filter(commuter=commuter, bus_stop=stop)
    if saved.exists():
        saved.delete()
        messages.info(request, 'Bus stop removed from saved stops.')
    else:
        SavedStop.objects.create(commuter=commuter, bus_stop=stop)
        messages.success(request, 'Bus stop saved.')
    return redirect(request.POST.get('next', 'stop_list'))


@require_POST
@login_required
def toggle_favourite_route(request, pk):
    commuter, _ = Commuter.objects.get_or_create(user=request.user)
    route = get_object_or_404(Route, pk=pk)
    favourite = FavouriteRoute.objects.filter(commuter=commuter, route=route)
    if favourite.exists():
        favourite.delete()
        messages.info(request, 'Favourite route removed.')
    else:
        FavouriteRoute.objects.create(commuter=commuter, route=route)
        messages.success(request, 'Route added to favourites.')
    return redirect(request.POST.get('next', 'route_list'))


@role_required('ADMIN', 'OPERATOR')
def reports(request):
    trips = Trip.objects.select_related('bus', 'driver', 'route').order_by('-created_at')
    if get_role(request.user) == 'OPERATOR':
        trips = trips.filter(bus__operator__user=request.user)
    context = {
        'total_buses': Bus.objects.count() if get_role(request.user) == 'ADMIN' else Bus.objects.filter(operator__user=request.user).count(),
        'total_drivers': Driver.objects.count() if get_role(request.user) == 'ADMIN' else Driver.objects.filter(operator__user=request.user).count(),
        'total_routes': Route.objects.count() if get_role(request.user) == 'ADMIN' else Route.objects.filter(operator__user=request.user).count(),
        'total_stops': BusStop.objects.count(),
        'active_trips': trips.filter(status='IN_PROGRESS').count(),
        'completed_trips': trips.filter(status='COMPLETED').count(),
        'total_trips': trips.count(),
        'trips': trips[:50],
    }
    return render(request, 'reports/reports.html', context)
