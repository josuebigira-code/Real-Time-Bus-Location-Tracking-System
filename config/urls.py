
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path
from . import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # Home
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),

    # Accounts
    path('login/', views.login_page, name='login'),
    path('register/', views.register_page, name='register'),
    path('logout/', views.logout_page, name='logout'),
    path(
        'password-reset/',
        auth_views.PasswordResetView.as_view(
            template_name='accounts/password_reset_form.html',
            email_template_name='accounts/password_reset_email.html',
            subject_template_name='accounts/password_reset_subject.txt',
            success_url='/password-reset/done/',
        ),
        name='password_reset',
    ),
    path(
        'password-reset/done/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='accounts/password_reset_done.html',
        ),
        name='password_reset_done',
    ),
    path(
        'password-reset/confirm/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='accounts/password_reset_confirm.html',
            success_url='/password-reset/complete/',
        ),
        name='password_reset_confirm',
    ),
    path(
        'password-reset/complete/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='accounts/password_reset_complete.html',
        ),
        name='password_reset_complete',
    ),

    # Dashboards
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('operator-dashboard/', views.operator_dashboard, name='operator_dashboard'),

    # Buses and drivers
    path('buses/', views.bus_list, name='bus_list'),
    path('buses/create/', views.bus_create, name='bus_create'),
    path('buses/<int:pk>/edit/', views.bus_edit, name='bus_edit'),
    path('buses/<int:pk>/delete/', views.bus_delete, name='bus_delete'),
    path('drivers/', views.driver_list, name='driver_list'),
    path('drivers/create/', views.driver_create, name='driver_create'),
    path('drivers/<int:pk>/edit/', views.driver_edit, name='driver_edit'),
    path('drivers/<int:pk>/delete/', views.driver_delete, name='driver_delete'),
    path('driver/dashboard/', views.driver_dashboard, name='driver_dashboard'),
    path('trips/<int:pk>/start/', views.start_trip, name='trip_start'),
    path('trips/<int:pk>/end/', views.end_trip, name='trip_end'),
    path('trips/<int:pk>/location/', views.update_location, name='trip_location'),

    # Routes and bus stops
    path('routes/', views.route_list, name='route_list'),
    path('api/routes/map/', views.route_map_data, name='route_map_data'),
    path('api/places/search/', views.place_search, name='place_search'),
    path('api/geocode/', views.place_search, name='geocode'),
    path('api/stops/', views.api_stops, name='api_stops'),
    path('api/routes/', views.api_routes, name='api_routes'),
    path('api/route-geometry/', views.route_geometry, name='route_geometry'),
    path('api/commuter-context/', views.commuter_context, name='commuter_context'),
    path('api/journeys/options/', views.journey_options, name='journey_options'),
    path('api/journeys/reservations/', views.create_seat_reservation, name='create_seat_reservation'),
    path('driver/reservations/<int:pk>/', views.update_seat_reservation, name='update_seat_reservation'),
    path('journeys/', views.journey_planner, name='journey_planner'),
    path('routes/create/', views.route_create, name='route_create'),
    path('routes/<int:pk>/stops/', views.route_stops, name='route_stops'),
    path('routes/<int:pk>/stops/<int:stop_pk>/delete/', views.route_stop_delete, name='route_stop_delete'),
    path('routes/<int:pk>/edit/', views.route_edit, name='route_edit'),
    path('routes/<int:pk>/delete/', views.route_delete, name='route_delete'),
    path('schedules/', views.schedule_list, name='schedule_list'),
    path('schedules/create/', views.schedule_create, name='schedule_create'),
    path('fares/', views.fare_list, name='fare_list'),
    path('fares/create/', views.fare_create, name='fare_create'),
    path('stops/', views.stop_list, name='stop_list'),
    path('stops/create/', views.stop_create, name='stop_create'),
    path('stops/<int:pk>/edit/', views.stop_edit, name='stop_edit'),
    path('stops/<int:pk>/delete/', views.stop_delete, name='stop_delete'),
    path('stops/<int:pk>/toggle-save/', views.toggle_saved_stop, name='toggle_saved_stop'),
    path('routes/<int:pk>/toggle-favourite/', views.toggle_favourite_route, name='toggle_favourite_route'),

    # Tracking
    path('tracking/live/', views.live_tracking, name='live_tracking'),
    path('tracking/data/', views.tracking_data, name='tracking_data'),
    path('tracking/trips/', views.trip_list, name='trip_list'),
    path('tracking/trips/create/', views.trip_create, name='trip_create'),

    # Commuters and reports
    path('commuter/', views.commuter_home, name='commuter_home'),
    path('reports/', views.reports, name='reports'),
]
