from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from buses.models import Bus
from drivers.models import Driver
from routes.models import BusStop, Route, TransportOperator
from .models import Trip, BusLocation


class TrackingTests(TestCase):
    def setUp(self):
        self.operator = TransportOperator.objects.create(name='Test Operator', phone_number='+250700000002')
        self.route = Route.objects.create(
            operator=self.operator,
            route_code='R1',
            name='Test Route',
            origin='A',
            destination='B',
        )
        self.bus = Bus.objects.create(
            operator=self.operator,
            registration_number='RAB001',
            model='Test',
            manufacturer='Test',
            capacity=30,
        )
        user = User.objects.create_user(username='driver', password='StrongTestPass123!')
        self.driver = Driver.objects.create(
            user=user,
            operator=self.operator,
            license_number='LIC001',
            license_expiry_date='2030-01-01',
            phone_number='+250700000003',
        )
        self.trip = Trip.objects.create(
            bus=self.bus,
            driver=self.driver,
            route=self.route,
            status='IN_PROGRESS',
            started_at=timezone.now(),
        )
        BusLocation.objects.create(
            trip=self.trip,
            latitude=-1.9441,
            longitude=30.0619,
            speed_kmh=20,
            recorded_at=timezone.now(),
        )
        BusStop.objects.create(name='Central Stop', address='Kigali', latitude=-1.9451, longitude=30.0629)

    def test_tracking_data_returns_active_trip(self):
        response = self.client.get('/tracking/data/')
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data['trips']), 1)
        self.assertEqual(data['trips'][0]['bus'], 'RAB001')

    def test_driver_can_publish_kigali_gps_and_records_accuracy(self):
        self.driver.user.profile.role = 'DRIVER'
        self.driver.user.profile.save()
        self.client.login(username='driver', password='StrongTestPass123!')

        response = self.client.post(f'/trips/{self.trip.pk}/location/', {
            'latitude': '-1.9460',
            'longitude': '30.0640',
            'speed_kmh': '24.5',
            'heading_degrees': '180',
            'accuracy_meters': '8.5',
        })

        self.assertEqual(response.status_code, 200)
        location = self.trip.locations.latest('recorded_at')
        self.assertEqual(float(location.speed_kmh), 24.5)
        self.assertEqual(float(location.accuracy_meters), 8.5)

    def test_driver_gps_rejects_coordinates_outside_published_transit_area(self):
        self.driver.user.profile.role = 'DRIVER'
        self.driver.user.profile.save()
        self.client.login(username='driver', password='StrongTestPass123!')
        initial_count = self.trip.locations.count()

        response = self.client.post(f'/trips/{self.trip.pk}/location/', {
            'latitude': '-2.96',
            'longitude': '30.0',
        })

        self.assertEqual(response.status_code, 400)
        self.assertIn('published transit area', response.json()['error'])
        self.assertEqual(self.trip.locations.count(), initial_count)
