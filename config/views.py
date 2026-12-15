
from django.shortcuts import render


def home(request):
    return render(request, 'home.html')


def login_page(request):
    return render(request, 'accounts/login.html')


def register_page(request):
    return render(request, 'accounts/register.html')


def admin_dashboard(request):
    return render(request, 'dashboard/admin_dashboard.html')


def operator_dashboard(request):
    return render(request, 'dashboard/operator_dashboard.html')


def bus_list(request):
    return render(request, 'buses/bus_list.html', {'buses': []})


def driver_list(request):
    return render(request, 'drivers/driver_list.html', {'drivers': []})


def route_list(request):
    return render(request, 'routes/route_list.html', {'routes': []})


def stop_list(request):
    return render(request, 'routes/stop_list.html', {'stops': []})


def live_tracking(request):
    return render(request, 'tracking/live_tracking.html', {'active_trips': []})


def trip_list(request):
    return render(request, 'tracking/trip_list.html', {'trips': []})


def commuter_home(request):
    return render(request, 'commuters/commuter_home.html', {'saved_stops': []})


def reports(request):
    return render(request, 'reports/reports.html', {'trips': []})
