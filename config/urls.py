
from django.contrib import admin
from django.urls import path
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Home
    path('', views.home, name='home'),

    # Accounts
    path('login/', views.login_page, name='login'),
    path('register/', views.register_page, name='register'),

    # Dashboards
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('operator-dashboard/', views.operator_dashboard, name='operator_dashboard'),

    # Buses and drivers
    path('buses/', views.bus_list, name='bus_list'),
    path('drivers/', views.driver_list, name='driver_list'),

    # Routes and bus stops
    path('routes/', views.route_list, name='route_list'),
    path('stops/', views.stop_list, name='stop_list'),

    # Tracking
    path('tracking/live/', views.live_tracking, name='live_tracking'),
    path('tracking/trips/', views.trip_list, name='trip_list'),

    # Commuters and reports
    path('commuter/', views.commuter_home, name='commuter_home'),
    path('reports/', views.reports, name='reports'),
]
