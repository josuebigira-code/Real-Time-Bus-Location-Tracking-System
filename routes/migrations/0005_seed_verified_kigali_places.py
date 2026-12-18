from django.db import migrations


AREAS = [
    {
        'name': 'Downtown',
        'latitude': -1.9429011,
        'longitude': 30.0575428,
        'osm_type': 'way',
        'osm_id': '553121844',
        'place_type': 'commercial',
        'address': 'DownTown, KN 87 Street, Nyarugenge, City of Kigali, Rwanda',
    },
    {
        'name': 'Kimihurura',
        'latitude': -1.9528328,
        'longitude': 30.0817531,
        'osm_type': 'node',
        'osm_id': '3212740905',
        'place_type': 'neighbourhood',
        'address': 'Kimihurura, Gasabo District, City of Kigali, Rwanda',
    },
    {
        'name': 'Nyamirambo',
        'latitude': -1.9638560,
        'longitude': 30.0599307,
        'osm_type': 'node',
        'osm_id': '281686851',
        'place_type': 'suburb',
        'address': 'Nyamirambo, Nyarugenge District, City of Kigali, Rwanda',
    },
    {
        'name': 'Kanombe',
        'latitude': -1.9617271,
        'longitude': 30.1464607,
        'osm_type': 'node',
        'osm_id': '317754056',
        'place_type': 'suburb',
        'address': 'Kanombe, Kicukiro District, City of Kigali, Rwanda',
    },
    {
        'name': 'Masaka',
        'latitude': -1.9962718,
        'longitude': 30.1920447,
        'osm_type': 'node',
        'osm_id': '3588222834',
        'place_type': 'town',
        'address': 'Masaka, City of Kigali, Rwanda',
    },
    {
        'name': 'Kabuga',
        'latitude': -1.9792935,
        'longitude': 30.2248539,
        'osm_type': 'node',
        'osm_id': '8825951079',
        'place_type': 'suburb',
        'address': 'Kabuga, Gasabo District, City of Kigali, Rwanda',
    },
    {
        'name': 'Gatsata / Karuruma',
        'latitude': -1.8964160,
        'longitude': 30.0568861,
        'osm_type': 'node',
        'osm_id': '3645368748',
        'place_type': 'town',
        'address': 'Gatsata / Karuruma, City of Kigali, Rwanda',
    },
    {
        'name': 'Kimironko',
        'latitude': -1.9426180,
        'longitude': 30.1382016,
        'osm_type': 'node',
        'osm_id': '317754058',
        'place_type': 'suburb',
        'address': 'Kimironko, Gasabo District, City of Kigali, Rwanda',
    },
    {
        'name': 'Kacyiru',
        'latitude': -1.9368609,
        'longitude': 30.0787659,
        'osm_type': 'node',
        'osm_id': '3212740904',
        'place_type': 'neighbourhood',
        'address': 'Kacyiru, Gasabo District, City of Kigali, Rwanda',
    },
    {
        'name': 'Kinyinya',
        'latitude': -1.9180033,
        'longitude': 30.1123674,
        'osm_type': 'node',
        'osm_id': '317706129',
        'place_type': 'village',
        'address': 'Kinyinya, City of Kigali, Rwanda',
    },
]

STOPS = [
    {
        'name': 'Kicukiro Centre',
        'latitude': -1.9808442,
        'longitude': 30.1047401,
        'address': 'KK 15 Road, Kicukiro District',
        'osm_type': 'node',
        'osm_id': '5487951289',
    },
    {
        'name': 'Nyamirambo to Mageragere Pick up',
        'latitude': -1.9770847,
        'longitude': 30.0506133,
        'address': 'KN 182 Street, Nyamirambo, Nyarugenge District',
        'osm_type': 'node',
        'osm_id': '5879446581',
    },
]


def seed_verified_places(apps, schema_editor):
    KigaliArea = apps.get_model('routes', 'KigaliArea')
    BusStop = apps.get_model('routes', 'BusStop')

    for area in AREAS:
        osm_type = area['osm_type']
        osm_id = area['osm_id']
        KigaliArea.objects.update_or_create(
            osm_type=osm_type,
            osm_id=osm_id,
            defaults={
                'name': area['name'],
                'latitude': area['latitude'],
                'longitude': area['longitude'],
                'place_type': area['place_type'],
                'address': area['address'],
                'is_active': True,
            },
        )

    for stop in STOPS:
        BusStop.objects.get_or_create(
            name=stop['name'],
            defaults={
                'latitude': stop['latitude'],
                'longitude': stop['longitude'],
                'address': stop['address'],
                'description': (
                    'OpenStreetMap-mapped bus stop; no operator-published route or timetable is implied. '
                    f'https://www.openstreetmap.org/{stop["osm_type"]}/{stop["osm_id"]}'
                ),
                'is_active': True,
            },
        )


class Migration(migrations.Migration):

    dependencies = [
        ('routes', '0004_kigaliarea'),
    ]

    operations = [
        migrations.RunPython(seed_verified_places, migrations.RunPython.noop),
    ]
