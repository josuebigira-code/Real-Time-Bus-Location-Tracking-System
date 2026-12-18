from django.db import migrations


STATIONS = [
    {
        'name': 'Nyabugogo Bus Station',
        'latitude': -1.9408419,
        'longitude': 30.0446180,
        'address': 'Kimisagara, Nyarugenge District',
        'osm_type': 'way',
        'osm_id': '253125007',
    },
    {
        'name': 'Kimironko Taxi Park',
        'latitude': -1.9495830,
        'longitude': 30.1255913,
        'address': 'KG 194 Street, Kimironko, Gasabo District',
        'osm_type': 'way',
        'osm_id': '143205338',
    },
    {
        'name': 'Remera Bus Station',
        'latitude': -1.9587147,
        'longitude': 30.1190446,
        'address': 'KG 109 Street, Gasabo District',
        'osm_type': 'way',
        'osm_id': '177858383',
    },
    {
        'name': 'Kigali CBD Bus Station',
        'latitude': -1.9434706,
        'longitude': 30.0572791,
        'address': 'KN 82 Street, Nyarugenge District',
        'osm_type': 'node',
        'osm_id': '6212388568',
    },
    {
        'name': 'Kacyiru Bus Station',
        'latitude': -1.9365686,
        'longitude': 30.0812326,
        'address': 'KG 574 Street, Kacyiru, Gasabo District',
        'osm_type': 'way',
        'osm_id': '410338287',
    },
    {
        'name': 'Nyanza Bus and Taxi Park',
        'latitude': -2.0009541,
        'longitude': 30.0912124,
        'address': 'KK 15 Road, Nyanza, Kicukiro District',
        'osm_type': 'node',
        'osm_id': '10931526437',
    },
]


def seed_stations(apps, schema_editor):
    BusStop = apps.get_model('routes', 'BusStop')
    for station in STATIONS:
        BusStop.objects.get_or_create(
            name=station['name'],
            defaults={
                'latitude': station['latitude'],
                'longitude': station['longitude'],
                'address': station['address'],
                'description': (
                    'Mapped bus station/park. Location source: OpenStreetMap '
                    f'{station["osm_type"]} {station["osm_id"]} '
                    '(https://www.openstreetmap.org/'
                    f'{station["osm_type"]}/{station["osm_id"]}). '
                    'Verify with the station operator before publishing route schedules.'
                ),
                'is_active': True,
            },
        )


class Migration(migrations.Migration):

    dependencies = [
        ('routes', '0002_transportoperator_user'),
    ]

    operations = [
        migrations.RunPython(seed_stations, migrations.RunPython.noop),
    ]
