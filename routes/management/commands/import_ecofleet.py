import hashlib
import json
import math
from decimal import Decimal, InvalidOperation
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from routes.models import (
    BusStop,
    DataSource,
    Route,
    RouteStop,
    TransportOperator,
)


API_ROOT = 'https://api.ecofleet.rw/api/v1'
RWANDA_BOUNDS = (-2.95, -0.95, 28.80, 30.95)


class Command(BaseCommand):
    help = 'Import route geometry and ordered stops from the public Ecofleet route API.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--route-ids',
            default='',
            help='Comma-separated route IDs; overrides the default supplied ID file.',
        )
        parser.add_argument(
            '--route-ids-file',
            default='routes/data/ecofleet_route_ids.json',
            help='JSON array of public Ecofleet route IDs supplied for import.',
        )
        parser.add_argument('--dry-run', action='store_true')

    def handle(self, *args, **options):
        if options['route_ids']:
            route_ids = [value.strip() for value in options['route_ids'].split(',') if value.strip()]
        else:
            ids_path = Path(options['route_ids_file'])
            if not ids_path.is_absolute():
                ids_path = Path.cwd() / ids_path
            try:
                route_ids = json.loads(ids_path.read_text(encoding='utf-8'))
            except (OSError, json.JSONDecodeError) as error:
                raise CommandError(f'Cannot read route ID list: {error}') from error
        if (
            not isinstance(route_ids, list)
            or not route_ids
            or any(not str(value).isdigit() for value in route_ids)
        ):
            raise CommandError('Route ID file must contain a non-empty JSON array of numeric IDs.')
        route_ids = list(dict.fromkeys(str(value) for value in route_ids))

        payloads = []
        failures = []
        for route_id in route_ids:
            try:
                body = self._fetch(f'{API_ROOT}/new-route-management/{route_id}')
                envelope = json.loads(body)
                route = envelope.get('data')
                if envelope.get('status') != 'success' or not isinstance(route, dict):
                    raise ValueError('API returned no route data.')
                self._validate_route(route, route_id)
                payloads.append((route_id, body, route))
            except (HTTPError, URLError, TimeoutError, json.JSONDecodeError, ValueError) as error:
                failures.append(f'{route_id}: {error}')

        if failures:
            raise CommandError(
                f'{len(failures)} route records failed validation; no database changes made. '
                + '; '.join(failures[:8])
            )

        all_stops = sum(len(route['routeStops']) for _, _, route in payloads)
        self.stdout.write(
            f'Validated {len(payloads)} Ecofleet route records and {all_stops} ordered stop references.'
        )
        self.stdout.write(
            'Source operator validation status: '
            f'{sum(bool(route.get("is_validated")) for _, _, route in payloads)} validated, '
            f'{sum(not bool(route.get("is_validated")) for _, _, route in payloads)} not validated.'
        )
        if options['dry_run']:
            self.stdout.write(self.style.SUCCESS('Dry run complete; no database changes made.'))
            return

        checksum = hashlib.sha256(
            b''.join(body for _, body, _ in payloads)
        ).hexdigest()
        imported_routes = 0
        imported_stops = set()
        with transaction.atomic():
            source, _ = DataSource.objects.update_or_create(
                name='Ecofleet Solutions public route catalog',
                kind='OPERATOR',
                defaults={
                    'url': 'https://bisi.ecofleet.rw/',
                    'provider': 'Ecofleet Solutions',
                    'feed_version': timezone.now().date().isoformat(),
                    'checksum_sha256': checksum,
                    'status': 'PENDING',
                    'downloaded_at': timezone.now(),
                    'imported_at': timezone.now(),
                    'notes': (
                        'Routes imported from the public Bisi/Ecofleet API. '
                        'Each route retains the source validation flag; this import '
                        'does not certify operator service, schedules, fares, or GPS.'
                    ),
                    'is_active': True,
                },
            )
            operator, _ = TransportOperator.objects.update_or_create(
                name='Ecofleet route catalog (source)',
                defaults={
                    'phone_number': '',
                    'email': '',
                    'address': 'Data-source catalog only; not an operating bus company account.',
                    'is_active': True,
                },
            )

            for route_id, _, payload in payloads:
                route_stops = sorted(
                    payload['routeStops'],
                    key=lambda item: int(item.get('sequence', 0)),
                )
                resolved = []
                cumulative_km = Decimal('0')
                has_complete_distance = True
                for item in route_stops:
                    stop_payload = item.get('stop') or {}
                    stop_id = str(item.get('stopId') or stop_payload.get('id') or '').strip()
                    coordinates = self._coordinates(stop_payload)
                    if not stop_id or coordinates is None:
                        continue
                    longitude, latitude = coordinates
                    stop_name = (
                        stop_payload.get('canonicalName')
                        or item.get('displayName')
                        or f'Ecofleet stop {stop_id}'
                    ).strip()[:150]
                    stop, _ = BusStop.objects.update_or_create(
                        source_identifier=f'ecofleet-stop:{stop_id}',
                        defaults={
                            'name': stop_name,
                            'address': '',
                            'latitude': latitude,
                            'longitude': longitude,
                            'description': (
                                f'Operator-sourced stop ID {stop_id}. '
                                'Imported from the public Ecofleet route catalog; '
                                'verify boarding access locally.'
                            ),
                            'is_active': True,
                        },
                    )
                    imported_stops.add(stop.pk)
                    previous_km = item.get('distance_from_prev_stop_km')
                    try:
                        if previous_km is None:
                            has_complete_distance = False
                        elif has_complete_distance:
                            cumulative_km += Decimal(str(previous_km))
                    except InvalidOperation:
                        has_complete_distance = False
                    resolved.append((item, stop, cumulative_km if has_complete_distance else None))

                if len(resolved) < 2:
                    continue
                source_name = str(payload.get('name') or route_id).strip()[:30]
                route_name = str(
                    payload.get('longName') or payload.get('name') or route_id
                ).strip()[:150]
                distance = self._decimal_or_none(payload.get('distance'))
                geometry = self._geometry_json(payload.get('route_path'))
                source_url = f'https://bisi.ecofleet.rw/route/{route_id}'
                origin = resolved[0][1].name
                destination = resolved[-1][1].name

                route, _ = Route.objects.update_or_create(
                    source_identifier=f'ecofleet-route:{route_id}',
                    defaults={
                        'operator': operator,
                        'route_code': source_name,
                        'name': route_name,
                        'origin': origin,
                        'destination': destination,
                        'description': (
                            f'Public Ecofleet source route {route_id}. '
                            f'Operator validation: {"yes" if payload.get("is_validated") else "no"}. '
                            'Schedules and fares are not supplied by this import.'
                        ),
                        'source_url': source_url,
                        'source_is_validated': bool(payload.get('is_validated')),
                        'reported_distance_km': distance,
                        'geometry_geojson': geometry,
                        'is_active': bool(payload.get('isActive', False)),
                    },
                )
                route.route_stops.filter(direction='OUTBOUND').delete()
                for order, (_, stop, distance_from_start) in enumerate(resolved, start=1):
                    RouteStop.objects.create(
                        route=route,
                        bus_stop=stop,
                        stop_order=order,
                        direction='OUTBOUND',
                        distance_from_start_km=distance_from_start,
                    )
                imported_routes += 1

        self.stdout.write(self.style.SUCCESS(
            f'Imported {imported_routes} source routes and {len(imported_stops)} unique source stops. '
            'Routes with no usable coordinates were skipped.'
        ))

    def _fetch(self, url):
        request = Request(
            url,
            headers={
                'User-Agent': 'KigaliSmartTransit/1.0 (public route data import)',
                'Accept': 'application/json',
            },
        )
        with urlopen(request, timeout=20) as response:
            return response.read()

    def _validate_route(self, route, expected_id):
        if str(route.get('id')) != expected_id:
            raise ValueError('Route ID does not match the requested ID.')
        if not isinstance(route.get('routeStops'), list):
            raise ValueError('Route has no ordered stop list.')
        for item in route['routeStops']:
            if not isinstance(item, dict):
                raise ValueError('Route contains an invalid stop record.')
            coordinates = self._coordinates(item.get('stop') or {})
            if coordinates is not None:
                longitude, latitude = coordinates
                min_lat, max_lat, min_lon, max_lon = RWANDA_BOUNDS
                if not (min_lat <= latitude <= max_lat and min_lon <= longitude <= max_lon):
                    raise ValueError(f'Stop coordinate is outside the Rwanda import bounds: {coordinates}')

    def _coordinates(self, stop):
        location = stop.get('location') or {}
        values = location.get('coordinates')
        try:
            if isinstance(values, list) and len(values) >= 2:
                longitude, latitude = float(values[0]), float(values[1])
            else:
                latitude, longitude = float(stop['lat']), float(stop['lon'])
        except (KeyError, TypeError, ValueError):
            return None
        if not (math.isfinite(latitude) and math.isfinite(longitude)):
            return None
        return longitude, latitude

    def _decimal_or_none(self, value):
        if value is None:
            return None
        try:
            return Decimal(str(value)).quantize(Decimal('0.01'))
        except InvalidOperation:
            return None

    def _geometry_json(self, geometry):
        if not isinstance(geometry, dict) or geometry.get('type') != 'LineString':
            return ''
        coordinates = geometry.get('coordinates')
        if not isinstance(coordinates, list) or len(coordinates) < 2:
            return ''
        for coordinate in coordinates:
            if not isinstance(coordinate, list) or len(coordinate) < 2:
                return ''
            try:
                longitude, latitude = float(coordinate[0]), float(coordinate[1])
            except (TypeError, ValueError):
                return ''
            min_lat, max_lat, min_lon, max_lon = RWANDA_BOUNDS
            if not (min_lat <= latitude <= max_lat and min_lon <= longitude <= max_lon):
                return ''
        return json.dumps(geometry, separators=(',', ':'))
