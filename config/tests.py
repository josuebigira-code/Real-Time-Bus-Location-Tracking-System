import json
from datetime import timedelta
from io import BytesIO
from urllib.error import URLError
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import TestCase
from django.utils import timezone

from buses.models import Bus
from drivers.models import Driver
from routes.models import BusStop, KigaliArea, Route, RouteStop, TransportOperator
from tracking.models import BusLocation, SeatReservation, Trip


class PublicTransitPagesTests(TestCase):
    def setUp(self):
        self.operator = TransportOperator.objects.create(
            name='Kigali Test Transit',
            phone_number='+250700000000',
        )
        self.origin = BusStop.objects.create(
            name='City Center',
            latitude=-1.9441,
            longitude=30.0619,
        )
        self.destination = BusStop.objects.create(
            name='Convention Center',
            latitude=-1.9578,
            longitude=30.0925,
        )
        self.route = Route.objects.create(
            operator=self.operator,
            route_code='KGL-1',
            name='City Center - Convention Center',
            origin='City Center',
            destination='Convention Center',
        )
        RouteStop.objects.create(route=self.route, bus_stop=self.origin, stop_order=1)
        RouteStop.objects.create(route=self.route, bus_stop=self.destination, stop_order=2)

    def test_homepage_route_and_stop_links_are_public(self):
        homepage = self.client.get('/')
        self.assertEqual(homepage.status_code, 200)
        self.assertContains(homepage, 'language-select')
        self.assertContains(homepage, 'theme-toggle')
        self.assertEqual(self.client.get('/routes/').status_code, 200)
        self.assertEqual(self.client.get('/stops/').status_code, 200)
        self.assertEqual(self.client.get('/journeys/').status_code, 200)
        self.assertEqual(self.client.get('/about/').status_code, 200)

    def test_account_creation_has_accessible_password_controls(self):
        response = self.client.get('/register/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'data-toggle-password')
        self.assertContains(response, 'There is no shared default login')
        login_page = self.client.get('/login/')
        self.assertContains(login_page, 'Sign in with the username and password you chose')
        self.assertContains(login_page, 'Forgot your password?')

    def test_route_map_api_returns_recorded_kigali_routes_and_stops(self):
        response = self.client.get('/api/routes/map/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data['routes']), 1)
        self.assertGreaterEqual(len(data['stops']), 8)
        self.assertIn('Nyabugogo Bus Station', {stop['name'] for stop in data['stops']})

    def test_journey_api_matches_route_and_returns_live_arrival_estimate(self):
        user = User.objects.create_user(username='route-driver', password='StrongTestPass123!')
        driver = Driver.objects.create(
            user=user,
            operator=self.operator,
            license_number='KGL-LIC-1',
            license_expiry_date='2030-01-01',
            phone_number='+250700000001',
        )
        bus = Bus.objects.create(
            operator=self.operator,
            registration_number='RAB-KGL-1',
            model='City',
            manufacturer='BusWorks',
            capacity=30,
        )
        trip = Trip.objects.create(
            bus=bus,
            driver=driver,
            route=self.route,
            status='IN_PROGRESS',
        )
        BusLocation.objects.create(
            trip=trip,
            latitude=-1.9441,
            longitude=30.0619,
            speed_kmh=18,
            recorded_at=timezone.now(),
        )

        response = self.client.get('/api/journeys/options/', {
            'origin_lat': '-1.9442',
            'origin_lon': '30.0620',
            'destination': self.destination.pk,
        })

        self.assertEqual(response.status_code, 200)
        route = response.json()['routes'][0]
        self.assertEqual(route['code'], 'KGL-1')
        self.assertEqual(route['buses'][0]['bus'], 'RAB-KGL-1')
        self.assertIsNotNone(route['buses'][0]['eta_minutes'])

    def test_journey_search_accepts_arbitrary_destination_coordinates_inside_service_area(self):
        response = self.client.get('/api/journeys/options/', {
            'origin_lat': '-1.9442',
            'origin_lon': '30.0620',
            'destination_lat': str(self.destination.latitude),
            'destination_lon': str(self.destination.longitude),
            'destination_label': 'Kigali Convention Center',
        })

        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['destination'], 'Kigali Convention Center')
        self.assertEqual(data['routes'][0]['destination_stop_id'], self.destination.pk)

    def test_journey_search_accepts_destination_in_outer_published_corridor(self):
        response = self.client.get('/api/journeys/options/', {
            'origin_lat': '-2.35',
            'origin_lon': '30.10',
            'destination_lat': '-2.40',
            'destination_lon': '30.15',
            'destination_label': 'Nyamata corridor',
        })

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['destination'], 'Nyamata corridor')

    def test_journey_search_returns_an_inbound_direct_route(self):
        RouteStop.objects.create(
            route=self.route,
            bus_stop=self.destination,
            stop_order=1,
            direction='INBOUND',
        )
        RouteStop.objects.create(
            route=self.route,
            bus_stop=self.origin,
            stop_order=2,
            direction='INBOUND',
        )

        response = self.client.get('/api/journeys/options/', {
            'origin_lat': str(self.destination.latitude),
            'origin_lon': str(self.destination.longitude),
            'destination_lat': str(self.origin.latitude),
            'destination_lon': str(self.origin.longitude),
        })

        self.assertEqual(response.status_code, 200)
        inbound = [
            option for option in response.json()['routes']
            if option['direction'] == 'INBOUND'
        ]
        self.assertEqual(len(inbound), 1)
        self.assertEqual(inbound[0]['boarding_stop_id'], self.destination.pk)
        self.assertEqual(inbound[0]['destination_stop_id'], self.origin.pk)

    def test_journey_search_finds_a_single_transfer_at_a_shared_stop(self):
        transfer = BusStop.objects.create(
            name='Shared Transfer Stop',
            latitude=-1.9500,
            longitude=30.0750,
        )
        first_route = Route.objects.create(
            operator=self.operator,
            route_code='KGL-A',
            name='Route A',
            origin=self.origin.name,
            destination=transfer.name,
        )
        second_route = Route.objects.create(
            operator=self.operator,
            route_code='KGL-B',
            name='Route B',
            origin=transfer.name,
            destination=self.destination.name,
        )
        RouteStop.objects.create(route=first_route, bus_stop=self.origin, stop_order=1)
        RouteStop.objects.create(route=first_route, bus_stop=transfer, stop_order=2)
        RouteStop.objects.create(route=second_route, bus_stop=transfer, stop_order=1)
        RouteStop.objects.create(route=second_route, bus_stop=self.destination, stop_order=2)

        response = self.client.get('/api/journeys/options/', {
            'origin_lat': str(self.origin.latitude),
            'origin_lon': str(self.origin.longitude),
            'destination_lat': str(self.destination.latitude),
            'destination_lon': str(self.destination.longitude),
        })

        self.assertEqual(response.status_code, 200)
        transfers = [
            option for option in response.json()['routes']
            if option['kind'] == 'transfer'
        ]
        self.assertTrue(transfers)
        self.assertEqual(transfers[0]['transfer_stop'], transfer.name)
        self.assertEqual([leg['code'] for leg in transfers[0]['legs']], ['KGL-A', 'KGL-B'])

    @patch('config.views.urlopen')
    def test_place_search_includes_published_transit_corridors_and_excludes_outside_results(self, open_url):
        cache.clear()
        open_url.return_value = BytesIO(json.dumps([
            {
                'name': 'Kimironko',
                'display_name': 'Kimironko, Kigali, Rwanda',
                'lat': '-1.9495',
                'lon': '30.1255',
                'osm_type': 'node',
                'osm_id': 12345,
            },
            {
                'name': 'Nyamata',
                'display_name': 'Nyamata, Rwanda',
                'lat': '-2.35',
                'lon': '30.1',
                'osm_type': 'node',
                'osm_id': 67890,
            },
            {'name': 'Outside', 'display_name': 'Outside Rwanda transit area', 'lat': '-3.2', 'lon': '31.0'},
        ]).encode('utf-8'))

        response = self.client.get('/api/places/search/', {'q': 'Kimironko'})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [place['name'] for place in response.json()['results']],
            ['Kimironko', 'Nyamata'],
        )
        self.assertTrue(KigaliArea.objects.filter(osm_id='12345', name='Kimironko').exists())
        self.assertTrue(KigaliArea.objects.filter(osm_id='67890', name='Nyamata').exists())
        request = open_url.call_args.args[0]
        self.assertIn('BusTrackRwanda/1.0', request.get_header('User-agent'))
        self.assertIn('bounded=1', request.full_url)
        self.assertIn('viewbox=28.80%2C-0.95%2C30.95%2C-2.95', request.full_url)

    def test_passenger_reservation_and_driver_approval_respect_bus_capacity(self):
        driver_user = User.objects.create_user(username='scheduled-driver', password='DriverPass123!')
        driver_user.profile.role = 'DRIVER'
        driver_user.profile.save()
        driver = Driver.objects.create(
            user=driver_user,
            operator=self.operator,
            license_number='KGL-LIC-SCHEDULED',
            license_expiry_date='2030-01-01',
            phone_number='+250700000003',
        )
        bus = Bus.objects.create(
            operator=self.operator,
            registration_number='RAB-KGL-SCHEDULED',
            model='City',
            manufacturer='BusWorks',
            capacity=2,
        )
        trip = Trip.objects.create(
            bus=bus,
            driver=driver,
            route=self.route,
            status='SCHEDULED',
            scheduled_for=timezone.now() + timedelta(days=1),
        )
        passenger = User.objects.create_user(username='journey-passenger', password='PassengerPass123!')
        self.client.login(username='journey-passenger', password='PassengerPass123!')
        booking_response = self.client.post('/api/journeys/reservations/', {
            'trip': trip.pk,
            'boarding_stop': self.origin.pk,
            'destination_stop': self.destination.pk,
            'passengers': 2,
        })
        self.assertEqual(booking_response.status_code, 201)
        reservation = SeatReservation.objects.get(trip=trip, passenger=passenger)
        self.assertEqual(reservation.status, 'PENDING')

        self.client.logout()
        self.client.login(username='scheduled-driver', password='DriverPass123!')
        driver_dashboard = self.client.get('/driver/dashboard/')
        self.assertContains(driver_dashboard, 'journey-passenger')
        self.assertContains(driver_dashboard, '2 seats available')
        approval_response = self.client.post(f'/driver/reservations/{reservation.pk}/', {
            'action': 'approve',
            'approved_passengers': 2,
        })
        self.assertRedirects(approval_response, '/driver/dashboard/')
        reservation.refresh_from_db()
        self.assertEqual(reservation.status, 'APPROVED')
        self.assertEqual(reservation.approved_passengers, 2)

        other_passenger = User.objects.create_user(username='second-passenger', password='PassengerPass123!')
        self.client.logout()
        self.client.login(username='second-passenger', password='PassengerPass123!')
        second_booking = self.client.post('/api/journeys/reservations/', {
            'trip': trip.pk,
            'boarding_stop': self.origin.pk,
            'destination_stop': self.destination.pk,
            'passengers': 1,
        })
        self.assertEqual(second_booking.status_code, 201)
        second_reservation = SeatReservation.objects.get(trip=trip, passenger=other_passenger)
        self.client.logout()
        self.client.login(username='scheduled-driver', password='DriverPass123!')
        over_capacity = self.client.post(f'/driver/reservations/{second_reservation.pk}/', {
            'action': 'approve',
            'approved_passengers': 1,
        }, follow=True)
        self.assertContains(over_capacity, 'not enough seats remaining')
        second_reservation.refresh_from_db()
        self.assertEqual(second_reservation.status, 'PENDING')

        self.client.logout()
        self.client.login(username='journey-passenger', password='PassengerPass123!')
        dashboard_response = self.client.get('/commuter/')
        self.assertContains(dashboard_response, '2 places confirmed')
        self.assertContains(dashboard_response, '0 places available')

    def test_operator_can_create_driver_login_account(self):
        operator_user = User.objects.create_user(
            username='operator-user',
            password='OperatorPass123!',
        )
        operator_user.profile.role = 'OPERATOR'
        operator_user.profile.save()
        self.operator.user = operator_user
        self.operator.save()
        self.client.login(username='operator-user', password='OperatorPass123!')

        response = self.client.post('/drivers/create/', {
            'username': 'new-driver',
            'first_name': 'New',
            'last_name': 'Driver',
            'email': 'new-driver@example.com',
            'password': 'DriverStrongPass123!',
            'confirm_password': 'DriverStrongPass123!',
            'operator': self.operator.pk,
            'license_number': 'KGL-DRIVER-NEW',
            'license_expiry_date': '2030-01-01',
            'phone_number': '+250700000002',
            'assigned_bus': '',
            'assigned_route': '',
        })

        self.assertRedirects(response, '/drivers/')
        driver_user = User.objects.get(username='new-driver')
        self.assertEqual(driver_user.profile.role, 'DRIVER')
        self.assertTrue(driver_user.check_password('DriverStrongPass123!'))
        self.client.logout()
        self.assertTrue(self.client.login(username='new-driver', password='DriverStrongPass123!'))
        self.assertEqual(self.client.get('/driver/dashboard/').status_code, 200)

    def test_public_stop_and_route_apis_filter_verified_records(self):
        stops_response = self.client.get('/api/stops/', {'q': self.origin.name})
        self.assertEqual(stops_response.status_code, 200)
        self.assertEqual(
            [stop['name'] for stop in stops_response.json()['stops']],
            [self.origin.name],
        )

        route_response = self.client.get('/api/routes/', {
            'origin': str(self.origin.pk),
            'destination': str(self.destination.pk),
        })
        self.assertEqual(route_response.status_code, 200)
        self.assertEqual([route['code'] for route in route_response.json()['routes']], ['KGL-1'])
        self.assertFalse(route_response.json()['live_estimates_included'])

        reverse_route = Route.objects.create(
            operator=self.operator,
            route_code='KGL-2',
            name='Reverse direction',
            origin=self.destination.name,
            destination=self.origin.name,
        )
        RouteStop.objects.create(route=reverse_route, bus_stop=self.destination, stop_order=1)
        RouteStop.objects.create(route=reverse_route, bus_stop=self.origin, stop_order=2)
        cache.clear()
        reverse_response = self.client.get('/api/routes/', {
            'origin': str(self.origin.pk),
            'destination': str(self.destination.pk),
        })
        self.assertEqual([route['code'] for route in reverse_response.json()['routes']], ['KGL-1'])
        self.assertEqual(
            self.client.get('/api/stops/', {'q': 'x' * 121}).status_code,
            400,
        )

    @patch('config.views.urlopen')
    def test_route_geometry_returns_osrm_road_data_and_validates_coordinates(self, open_url):
        cache.clear()
        open_url.return_value = BytesIO(json.dumps({
            'code': 'Ok',
            'routes': [{
                'distance': 2500,
                'duration': 300,
                'geometry': {'coordinates': [[30.06, -1.94], [30.07, -1.95]]},
            }],
        }).encode('utf-8'))
        response = self.client.get('/api/route-geometry/', {
            'origin_lat': '-1.94',
            'origin_lon': '30.06',
            'destination_lat': '-1.95',
            'destination_lon': '30.07',
        })
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['road_routed'])
        self.assertEqual(response.json()['source'], 'OpenStreetMap road network via OSRM')
        self.assertEqual(response.json()['coordinates'], [[-1.94, 30.06], [-1.95, 30.07]])

        invalid_response = self.client.get('/api/route-geometry/', {
            'origin_lat': '-2.96',
            'origin_lon': '30.06',
            'destination_lat': '-1.95',
            'destination_lon': '30.07',
        })
        self.assertEqual(invalid_response.status_code, 400)
        self.assertEqual(open_url.call_count, 1)

    @patch('config.views.urlopen', side_effect=URLError('network unavailable'))
    def test_route_geometry_returns_explicit_estimate_when_osrm_is_unavailable(self, open_url):
        cache.clear()
        response = self.client.get('/api/route-geometry/', {
            'origin_lat': '-1.94',
            'origin_lon': '30.06',
            'destination_lat': '-1.95',
            'destination_lon': '30.07',
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()['road_routed'])
        self.assertEqual(response.json()['source'], 'straight-line estimate')
        self.assertIn('not a published bus route', response.json()['notice'])
        open_url.assert_called_once()

    @patch('config.views.urlopen')
    def test_commuter_context_caches_open_meteo_weather(self, open_url):
        cache.clear()
        open_url.return_value = BytesIO(json.dumps({
            'current': {
                'time': '2026-01-01T10:00',
                'temperature_2m': 21.5,
                'precipitation': 0.2,
                'weather_code': 61,
                'wind_speed_10m': 4.0,
            },
        }).encode('utf-8'))

        first_response = self.client.get('/api/commuter-context/')
        second_response = self.client.get('/api/commuter-context/')

        self.assertEqual(first_response.status_code, 200)
        self.assertEqual(first_response.json()['temperature_c'], 21.5)
        self.assertEqual(first_response.json()['source'], 'Open-Meteo')
        self.assertEqual(second_response.json(), first_response.json())
        open_url.assert_called_once()
