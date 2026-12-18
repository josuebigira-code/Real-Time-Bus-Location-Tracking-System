# Kigali Smart Transit
A Django-based real-time public transport platform for Kigali. The existing pilot frontend is branded BusTrack Rwanda; this phase establishes its database and backend foundation without replacing working screens.

## Features

- Role-aware authentication for administrators, transport operators, drivers and commuters
- Bus, driver, route, stop and trip management
- Authorized driver trip and GPS location operations
- Leaflet live tracking on OpenStreetMap Deutschland tiles with 15-second polling
- Distance and estimated-arrival calculations
- Kigali place search, with OpenStreetMap results saved as separate area records
- Seeded, mapped Kigali bus hubs and searchable mapped areas; operators/admins must still publish route links
- Operator-published scheduled trips with passenger seat requests and driver approval
- Saved bus stops and favourite routes
- Operational reports and database-backed dashboards
- Persistent light/dark theme preference and an About/how-to-use page
- Language picker and shared translation helper for key screens (English, Kinyarwanda, French, and Swahili)

## Local Setup

```powershell
cd C:\Users\HP\Documents\REAL_TIME_BUS_TRACKING_SYSTEM
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.

## Phase 2: Verified GTFS and OSM import

The project does not guess real Kigali routes, stops, fares, or schedules. Existing seed records are clearly identified as OpenStreetMap mappings and must be checked by a transit operator. Use the GTFS importer only with an operator-authorized or publicly documented feed:

```powershell
python manage.py import_gtfs `
  --feed C:\data\kigali-gtfs.zip `
  --operator-name "Verified operator name" `
  --operator-phone "+250..." `
  --provider "Verified feed provider" `
  --source-url "https://verified-source.example/feed.zip" `
  --feed-version "2026-01" `
  --dry-run

python manage.py import_gtfs `
  --feed C:\data\kigali-gtfs.zip `
  --operator-name "Verified operator name" `
  --operator-phone "+250..." `
  --provider "Verified feed provider" `
  --source-url "https://verified-source.example/feed.zip"
```

The importer validates `stops.txt`, `routes.txt`, `trips.txt`, and `stop_times.txt`, rejects coordinates outside the Kigali study bounds, and records feed provenance in `DataSource`. It imports only supplied stop coordinates and route sequences. Without `--source-url`, the imported source and schedules remain unverified. Schedule imports use supplied `calendar.txt` and stop-time departure values; GTFS `calendar_dates.txt` exceptions are not yet represented and require operator review before using schedules operationally.

## Environment Variables

- `DJANGO_SECRET_KEY`: secret key used in production
- `DJANGO_DEBUG`: set `False` outside local development
- `DJANGO_ALLOWED_HOSTS`: comma-separated host names
- `DJANGO_EMAIL_BACKEND`: email backend; local development defaults to console output
- `DJANGO_EMAIL_HOST`, `DJANGO_EMAIL_PORT`, `DJANGO_EMAIL_USER`, `DJANGO_EMAIL_PASSWORD`
- `DJANGO_EMAIL_USE_TLS` and `DJANGO_DEFAULT_FROM_EMAIL`

Password reset links are printed to the runserver console in local development. Configure the SMTP environment variables above to deliver them by email in a deployed environment.

## Phase 1: Architecture and database foundation

The project uses Django's modular apps for business domains, server-rendered HTML for the current pilot, Django REST Framework for the API layer, PostgreSQL/PostGIS as the deployment database, and Django Channels with Redis for future live updates. SQLite remains the local zero-setup default. Set `DATABASE_ENGINE=postgis` and the `POSTGRES_*` variables from `.env.example` to use the PostGIS backend. A PostGIS server and its extension must be installed separately; GeoDjango needs platform GDAL/GEOS libraries. On Windows, install compatible GIS binaries and set `GDAL_LIBRARY_PATH` and `GEOS_LIBRARY_PATH` to their DLL locations before starting Django. `.env.example` is a reference file; Django does not load it automatically.

```text
config/       Project settings, URL routing, ASGI/WSGI entry points
accounts/     Authentication and user profiles
routes/       Operators, routes, stops, ordered route directions, schedules, fares
buses/        Bus fleet and vehicle metadata
drivers/      Driver profiles and assignments
tracking/     Trips, GPS location records, arrival estimates, seat reservations
commuters/    Passenger profiles, saved stops, favourite routes
templates/    Django HTML pages
static/       CSS, JavaScript, and local images
```

Core relationships:

- `TransportOperator` owns `Route` and `Bus` records; drivers belong to an operator.
- `Route` and `BusStop` are connected through `RouteStop`, which records stop order separately for outbound and inbound directions.
- `Schedule` and `Fare` belong to a route. Schedule/fare records are unverified by default and require a named source before they can be marked verified.
- `Trip` joins a bus, driver, and route; each `BusLocation` belongs to a trip. A trip is not a GPS source until an authorized driver sends location updates.
- `Commuter` connects an authenticated account to saved stops and favourite routes.

Phase 1 adds database configuration for SQLite/PostGIS, REST framework and Channels foundations, and constrained schedule/fare/directional-stop schema. Existing latitude/longitude columns are retained for compatibility with the current SQLite data; the geometry-field/backfill migration belongs with GIS integration after a PostGIS instance is provisioned. Current trip and map views use outbound stop sequences until the later route-planning/tracking stages add direction selection. No routes, schedules, fares, or live GPS positions are fabricated. Migrations remain the source of schema changes:

```powershell
python manage.py makemigrations
python manage.py migrate
python manage.py check
python manage.py test
```

For PostgreSQL setup, create the database, enable PostGIS (`CREATE EXTENSION postgis;`), configure the environment, then run migrations against that database. Example PowerShell configuration:

```powershell
$env:DATABASE_ENGINE = "postgis"
$env:POSTGRES_DB = "kigali_smart_transit"
$env:POSTGRES_USER = "postgres"
$env:POSTGRES_PASSWORD = "your-local-password"
$env:POSTGRES_HOST = "localhost"
$env:POSTGRES_PORT = "5432"
python manage.py migrate
```

On Windows, also set `$env:GDAL_LIBRARY_PATH` and `$env:GEOS_LIBRARY_PATH` to the installed GIS DLL paths. Do not copy real credentials into `.env.example` or commit them.

The shared layout rotates locally stored Kigali transport photographs on every page, with a gentle Ken Burns pan/zoom, crossfade, manual shuffle control, and contrast overlay. Photos are credited to Gilbrt2020 and Mrbobax under CC BY-SA 4.0 in the footer. The local background list can be customized in `static/js/backgrounds.js`; the checked-in photos work without third-party image hotlinks.

## Kigali Stops, Areas, and Routes

`python manage.py migrate` seeds six mapped bus stations/parks from OpenStreetMap: Nyabugogo, Kimironko, Remera, Kigali CBD, Kacyiru, and Nyanza. It also seeds the mapped Kicukiro Centre and Nyamirambo pick-up stops, plus ten searchable Kigali area/landmark records. Their source object references are included in the stop descriptions or area migration. These records do not claim that a route or timetable serves them.

The journey planner can search a Kigali place name through OpenStreetMap Nominatim or select a point on the map. Matching place results are stored as `KigaliArea` records and can be reviewed in Django admin. A `KigaliArea` is a searchable geographic place, not a confirmed bus stop. Admins/operators should add verified boarding stops and routes through the Stops and Routes pages (or Django admin), then assign ordered stops to each route.

OpenStreetMap data is © OpenStreetMap contributors and available under the Open Database License (ODbL). Search uses the public Nominatim service with query caching and a request limit; saved Kigali place records remain searchable if the service is offline.

## Public APIs and external data

- `GET /api/stops/` lists mapped and operator-recorded Kigali stops; optional `q` searches names/addresses.
- `GET /api/routes/` lists operator-published routes. Optional `q`, `corridor`, `origin`, and `destination` filters can match routes and ordered stop-to-stop connections.
- `GET /api/route-geometry/` accepts Kigali `origin_lat`, `origin_lon`, `destination_lat`, and `destination_lon`. It uses OSRM road geometry when available and labels the straight-line estimate fallback explicitly; neither result is a bus route or timetable.
- `GET /api/geocode/?q=...` searches bounded Kigali places with Nominatim and falls back to saved map results.
- `GET /api/commuter-context/` returns current Kigali weather from Open-Meteo, cached for 15 minutes. If unavailable, it reports that rather than inventing weather.

The stop/route API responses are cached for five minutes. OpenStreetMap Deutschland provides the map tiles, with OpenStreetMap contributor attribution. Public external services may rate-limit or become unavailable, so the interface displays saved-place and estimate fallbacks without presenting them as confirmed transit data.

Operators create future scheduled trips by setting the scheduled date/time on a trip. A logged-in passenger can request seats on a listed trip; the driver approves a count up to the remaining bus capacity. Pending requests are not confirmed seats. Bus location and arrival estimates still require an active driver trip with recent GPS data.

Accounts must use individual credentials chosen by each person. The application does not provide a shared default username or password.

The language picker stores each visitor’s choice in their browser. The main navigation and high-traffic public journey/account screens have translations; unlisted operational and administrative copy remains in English.

Example local PowerShell setup:

```powershell
$env:DJANGO_SECRET_KEY="replace-with-a-random-secret"
$env:DJANGO_DEBUG="False"
$env:DJANGO_ALLOWED_HOSTS="localhost,127.0.0.1"
```

## Validation

```powershell
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate
python manage.py test
```

## Tracking Data

GPS values should come only from authorized active-driver trips. The system labels missing or older-than-two-minute locations as unavailable or stale. Arrival estimates are informational and are not guarantees.
