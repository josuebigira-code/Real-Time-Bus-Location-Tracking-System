import csv
import hashlib
import tempfile
import zipfile
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from routes.models import (
    BusStop,
    DataSource,
    Route,
    RouteStop,
    Schedule,
    TransportOperator,
)


KIGALI_BOUNDS = {
    'min_lat': -2.15,
    'max_lat': -1.70,
    'min_lon': 29.70,
    'max_lon': 30.30,
}


class Command(BaseCommand):
    help = 'Validate and import a real GTFS feed for Kigali without inventing transit data.'

    def add_arguments(self, parser):
        parser.add_argument('--feed', required=True, help='GTFS ZIP or extracted directory')
        parser.add_argument('--operator-name', required=True, help='Verified operator name')
        parser.add_argument('--operator-phone', default='', help='Verified operator phone')
        parser.add_argument('--source-url', default='', help='Public or operator-provided feed URL')
        parser.add_argument('--provider', default='', help='Data provider or agency name')
        parser.add_argument('--feed-version', default='', help='Optional external feed version')
        parser.add_argument('--dry-run', action='store_true', help='Validate without database changes')

    def handle(self, *args, **options):
        feed_path = Path(options['feed']).expanduser()
        if not feed_path.exists():
            raise CommandError(f'GTFS feed does not exist: {feed_path}')

        extracted = None
        if feed_path.is_file():
            if not zipfile.is_zipfile(feed_path):
                raise CommandError('The feed file must be a valid GTFS ZIP archive.')
            extracted = tempfile.TemporaryDirectory(prefix='kigali_gtfs_')
            feed_dir = Path(extracted.name)
            with zipfile.ZipFile(feed_path, 'r') as archive:
                root = feed_dir.resolve()
                for member in archive.infolist():
                    target = (feed_dir / member.filename).resolve()
                    if root not in target.parents and target != root:
                        raise CommandError('GTFS ZIP contains an unsafe archive path.')
                archive.extractall(feed_dir)
            payload = feed_path.read_bytes()
        else:
            feed_dir = feed_path
            payload = self._directory_checksum(feed_dir)

        try:
            required = ('stops.txt', 'routes.txt', 'trips.txt', 'stop_times.txt')
            missing = [name for name in required if not (feed_dir / name).is_file()]
            if missing:
                raise CommandError(
                    'Missing required GTFS files: ' + ', '.join(missing)
                )

            stops = self._read_csv(feed_dir / 'stops.txt')
            routes = self._read_csv(feed_dir / 'routes.txt')
            trips = self._read_csv(feed_dir / 'trips.txt')
            stop_times = self._read_csv(feed_dir / 'stop_times.txt')
            calendar = self._read_optional_csv(feed_dir / 'calendar.txt')

            if not stops or not routes or not trips or not stop_times:
                raise CommandError('A required GTFS table is empty.')

            stop_validation = self._validate_stops(stops)
            route_ids = {row['route_id'] for row in routes}
            trip_route_ids = {row['route_id'] for row in trips}
            unknown_routes = sorted(trip_route_ids - route_ids)
            if unknown_routes:
                raise CommandError(
                    'Trips reference unknown route IDs: ' + ', '.join(unknown_routes[:10])
                )

            feed_checksum = (
                hashlib.sha256(payload).hexdigest()
                if isinstance(payload, bytes)
                else payload
            )
            self.stdout.write(
                f'Validated GTFS: {len(routes)} routes, {len(stops)} stops, '
                f'{len(trips)} trips, {len(stop_times)} stop-times.'
            )
            self.stdout.write(
                f'Kigali bounding-box stops: {stop_validation["within_bounds"]}; '
                f'rejected out-of-bounds stops: {stop_validation["outside_bounds"]}.'
            )

            if options['dry_run']:
                self.stdout.write(self.style.SUCCESS('Dry run complete; no database changes made.'))
                return

            with transaction.atomic():
                source, _ = DataSource.objects.update_or_create(
                    name=f"{options['operator_name']} GTFS",
                    kind='GTFS',
                    defaults={
                        'url': options['source_url'],
                        'provider': options['provider'] or options['operator_name'],
                        'feed_version': options['feed_version'],
                        'checksum_sha256': feed_checksum,
                        'status': 'PENDING',
                        'downloaded_at': timezone.now(),
                        'imported_at': timezone.now(),
                        'notes': (
                            'Imported with routes.management.import_gtfs. '
                            'Source status requires manual review; a URL alone does not verify its data.'
                        ),
                        'is_active': True,
                    },
                )

                operator, _ = TransportOperator.objects.update_or_create(
                    name=options['operator_name'],
                    defaults={
                        'phone_number': options['operator_phone'],
                        'is_active': True,
                    },
                )

                stop_map = self._import_stops(stops)
                route_map = self._import_routes(routes, trips, stop_times, stop_map, operator)
                self._import_schedules(
                    trips,
                    stop_times,
                    calendar,
                    route_map,
                    source,
                )

            self.stdout.write(
                self.style.SUCCESS(
                    f'Imported {len(route_map)} routes and {len(stop_map)} Kigali stops.'
                )
            )
        finally:
            if extracted is not None:
                extracted.cleanup()

    def _directory_checksum(self, feed_dir):
        digest = hashlib.sha256()
        for path in sorted(feed_dir.glob('*')):
            if path.is_file():
                digest.update(path.name.encode('utf-8'))
                digest.update(path.read_bytes())
        return digest.hexdigest()

    def _read_csv(self, path):
        with path.open('r', encoding='utf-8-sig', newline='') as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames:
                raise CommandError(f'GTFS file has no header: {path.name}')
            return list(reader)

    def _read_optional_csv(self, path):
        if not path.is_file():
            return []
        return self._read_csv(path)

    def _validate_stops(self, rows):
        within = 0
        outside = 0
        for row in rows:
            try:
                lat = float(row['stop_lat'])
                lon = float(row['stop_lon'])
            except (KeyError, TypeError, ValueError):
                raise CommandError('stops.txt contains a stop with missing or invalid coordinates.')
            if (
                KIGALI_BOUNDS['min_lat'] <= lat <= KIGALI_BOUNDS['max_lat']
                and KIGALI_BOUNDS['min_lon'] <= lon <= KIGALI_BOUNDS['max_lon']
            ):
                within += 1
            else:
                outside += 1
        return {'within_bounds': within, 'outside_bounds': outside}

    def _import_stops(self, rows):
        stop_map = {}
        for row in rows:
            stop_id = row.get('stop_id', '').strip()
            name = row.get('stop_name', '').strip()
            if not stop_id or not name:
                raise CommandError('stops.txt requires stop_id and stop_name.')
            try:
                lat = Decimal(row['stop_lat'])
                lon = Decimal(row['stop_lon'])
            except (KeyError, InvalidOperation):
                raise CommandError(f'Stop {stop_id} has invalid coordinates.')

            if not (
                Decimal(str(KIGALI_BOUNDS['min_lat'])) <= lat <= Decimal(str(KIGALI_BOUNDS['max_lat']))
                and Decimal(str(KIGALI_BOUNDS['min_lon'])) <= lon <= Decimal(str(KIGALI_BOUNDS['max_lon']))
            ):
                continue

            stop, _ = BusStop.objects.update_or_create(
                name=name,
                latitude=lat,
                longitude=lon,
                defaults={
                    'address': row.get('stop_desc', '').strip()[:255],
                    'description': (
                        f'GTFS stop_id {stop_id}. Imported from a supplied GTFS feed; '
                        'verify this boarding stop with the operating transport authority.'
                    ),
                    'is_active': True,
                },
            )
            stop_map[stop_id] = stop
        return stop_map

    def _import_routes(self, route_rows, trip_rows, stop_time_rows, stop_map, operator):
        trip_by_id = {row['trip_id']: row for row in trip_rows}
        stop_times_by_trip = {}
        for row in stop_time_rows:
            stop_times_by_trip.setdefault(row['trip_id'], []).append(row)

        route_map = {}
        for route_row in route_rows:
            route_id = route_row['route_id'].strip()
            if not route_id:
                continue
            route_name = (
                route_row.get('route_long_name', '').strip()
                or route_row.get('route_short_name', '').strip()
                or route_id
            )
            route_code = (
                route_row.get('route_short_name', '').strip()
                or route_id
            )
            route_trips = [
                row for row in trip_rows
                if row['route_id'].strip() == route_id
            ]
            if not route_trips:
                continue

            directions = {}
            for trip in route_trips:
                direction = 'INBOUND' if trip.get('direction_id', '0').strip() == '1' else 'OUTBOUND'
                directions.setdefault(direction, []).append(trip)

            terminal_names = {}
            for direction, direction_trips in directions.items():
                trip = sorted(
                    direction_trips,
                    key=lambda item: item['trip_id'],
                )[0]
                ordered = sorted(
                    stop_times_by_trip.get(trip['trip_id'], []),
                    key=lambda item: int(item['stop_sequence']),
                )
                names = [
                    stop_map[row['stop_id']].name
                    for row in ordered
                    if row['stop_id'] in stop_map
                ]
                terminal_names[direction] = (names[0] if names else '', names[-1] if names else '')

            origin = terminal_names.get('OUTBOUND', ('', ''))[0] or terminal_names.get('INBOUND', ('', ''))[0]
            destination = terminal_names.get('OUTBOUND', ('', ''))[1] or terminal_names.get('INBOUND', ('', ''))[1]

            route, _ = Route.objects.update_or_create(
                operator=operator,
                route_code=route_code,
                defaults={
                    'name': route_name,
                    'origin': origin or 'GTFS origin not supplied',
                    'destination': destination or 'GTFS destination not supplied',
                    'description': (
                        f'Imported from GTFS route_id {route_id}. '
                        'Verify route terminals and geometry with the transport operator.'
                    ),
                    'is_active': True,
                },
            )
            route_map[route_id] = route

            for direction, direction_trips in directions.items():
                trip = sorted(direction_trips, key=lambda item: item['trip_id'])[0]
                ordered = sorted(
                    stop_times_by_trip.get(trip['trip_id'], []),
                    key=lambda item: int(item['stop_sequence']),
                )
                route.route_stops.filter(direction=direction).delete()
                for index, stop_time in enumerate(ordered, start=1):
                    stop = stop_map.get(stop_time['stop_id'])
                    if not stop:
                        continue
                    RouteStop.objects.create(
                        route=route,
                        direction=direction,
                        bus_stop=stop,
                        stop_order=index,
                        distance_from_start_km=None,
                    )
        return route_map

    def _import_schedules(self, trips, stop_time_rows, calendar_rows, route_map, source):
        stop_times_by_trip = {}
        for row in stop_time_rows:
            stop_times_by_trip.setdefault(row['trip_id'], []).append(row)

        calendar_by_service = {row['service_id']: row for row in calendar_rows}
        weekday_columns = {
            'MON': 'monday',
            'TUE': 'tuesday',
            'WED': 'wednesday',
            'THU': 'thursday',
            'FRI': 'friday',
            'SAT': 'saturday',
            'SUN': 'sunday',
        }
        for trip in trips:
            route = route_map.get(trip['route_id'])
            if not route:
                continue
            service = calendar_by_service.get(trip['service_id'])
            if not service:
                continue
            try:
                effective_from = datetime.strptime(service['start_date'], '%Y%m%d').date()
                effective_until = datetime.strptime(service['end_date'], '%Y%m%d').date()
            except (KeyError, ValueError):
                continue

            trip_id = trip['trip_id']
            direction = 'INBOUND' if trip.get('direction_id', '0').strip() == '1' else 'OUTBOUND'
            ordered_stop_times = sorted(
                stop_times_by_trip.get(trip_id, []),
                key=lambda item: int(item['stop_sequence']),
            )
            if not ordered_stop_times:
                continue
            departure_text = (
                ordered_stop_times[0].get('departure_time', '')
                or ordered_stop_times[0].get('arrival_time', '')
            )
            try:
                hour, minute, second = departure_text.strip().split(':')
                departure = datetime.strptime(
                    f'{int(hour) % 24:02d}:{int(minute):02d}:{int(second):02d}',
                    '%H:%M:%S',
                ).time()
            except (AttributeError, ValueError):
                continue

            for weekday, column in weekday_columns.items():
                if service.get(column, '0') != '1':
                    continue
                Schedule.objects.update_or_create(
                    route=route,
                    direction=direction,
                    weekday=weekday,
                    departure_time=departure,
                    defaults={
                        'effective_from': effective_from,
                        'effective_until': effective_until,
                        'verification_status': 'UNVERIFIED',
                        'source_name': source.name,
                        'source_url': source.url,
                        'is_active': True,
                    },
                )
