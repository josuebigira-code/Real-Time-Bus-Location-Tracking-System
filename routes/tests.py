from django.contrib.auth.models import User
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase
from io import StringIO
from tempfile import TemporaryDirectory
from pathlib import Path

from .models import (
    BusStop,
    Fare,
    Route,
    RouteStop,
    Schedule,
    TransportOperator,
)


class TransportOperatorTests(TestCase):
    def test_operator_can_be_linked_to_an_existing_user(self):
        user = User.objects.create_user(username='operator', password='test-password')
        operator = TransportOperator.objects.create(
            user=user,
            name='Test Operator',
            phone_number='+250700000000',
        )

        self.assertEqual(user.operator_profile, operator)


class TransitSchemaTests(TestCase):
    def setUp(self):
        self.operator = TransportOperator.objects.create(
            name='Test Operator',
            phone_number='+250700000001',
        )
        self.route = Route.objects.create(
            operator=self.operator,
            route_code='TEST-1',
            name='Test Route',
            origin='Origin',
            destination='Destination',
        )
        self.stop = BusStop.objects.create(
            name='Test Stop',
            latitude=-1.9441,
            longitude=30.0619,
        )

    def test_route_stop_order_is_independent_for_each_direction(self):
        outbound = RouteStop.objects.create(
            route=self.route,
            bus_stop=self.stop,
            stop_order=1,
            direction='OUTBOUND',
        )
        inbound = RouteStop.objects.create(
            route=self.route,
            bus_stop=self.stop,
            stop_order=1,
            direction='INBOUND',
        )

        self.assertNotEqual(outbound.pk, inbound.pk)
        self.assertEqual(
            list(self.route.route_stops.values_list('direction', flat=True)),
            ['INBOUND', 'OUTBOUND'],
        )

    def test_same_direction_cannot_repeat_a_stop_order(self):
        RouteStop.objects.create(
            route=self.route,
            bus_stop=self.stop,
            stop_order=1,
            direction='OUTBOUND',
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                RouteStop.objects.create(
                    route=self.route,
                    bus_stop=self.stop,
                    stop_order=1,
                    direction='OUTBOUND',
                )

    def test_schedule_and_fare_records_are_unverified_by_default(self):
        schedule = Schedule.objects.create(
            route=self.route,
            weekday='MON',
            departure_time='08:00',
            effective_from='2026-01-01',
        )
        fare = Fare.objects.create(
            route=self.route,
            amount='500',
            effective_from='2026-01-01',
        )

        self.assertEqual(schedule.verification_status, 'UNVERIFIED')
        self.assertEqual(fare.verification_status, 'UNVERIFIED')

    def test_verified_fare_requires_a_source(self):
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Fare.objects.create(
                    route=self.route,
                    amount='500',
                    effective_from='2026-01-01',
                    verification_status='VERIFIED',
                )

    def test_gtfs_import_dry_run_validates_feed_without_creating_records(self):
        route_count = Route.objects.count()
        stop_count = BusStop.objects.count()
        with TemporaryDirectory() as directory:
            feed = Path(directory)
            (feed / 'stops.txt').write_text(
                'stop_id,stop_name,stop_lat,stop_lon,stop_desc\n'
                'A,Nyabugogo,-1.9408419,30.0446180,Test mapped location\n',
                encoding='utf-8',
            )
            (feed / 'routes.txt').write_text(
                'route_id,route_short_name,route_long_name\n'
                'R1,1,Test Route\n',
                encoding='utf-8',
            )
            (feed / 'trips.txt').write_text(
                'route_id,service_id,trip_id,direction_id\n'
                'R1,MON-RUN,T1,0\n',
                encoding='utf-8',
            )
            (feed / 'stop_times.txt').write_text(
                'trip_id,arrival_time,departure_time,stop_id,stop_sequence\n'
                'T1,08:00:00,08:00:00,A,1\n',
                encoding='utf-8',
            )

            output = StringIO()
            call_command(
                'import_gtfs',
                feed=str(feed),
                operator_name='Test GTFS Operator',
                dry_run=True,
                stdout=output,
            )

        self.assertIn('Dry run complete', output.getvalue())
        self.assertEqual(Route.objects.count(), route_count)
        self.assertEqual(BusStop.objects.count(), stop_count)
