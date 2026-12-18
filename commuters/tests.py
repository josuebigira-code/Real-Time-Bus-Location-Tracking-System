from django.contrib.auth.models import User
from django.db import IntegrityError
from django.test import TestCase

from commuters.models import Commuter, FavouriteRoute
from routes.models import Route, TransportOperator


class FavouriteRouteTests(TestCase):
    def test_commuter_cannot_favourite_the_same_route_twice(self):
        user = User.objects.create_user(username='commuter', password='test-password')
        commuter = Commuter.objects.create(user=user)
        operator = TransportOperator.objects.create(
            name='Test Operator',
            phone_number='+250700000000',
        )
        route = Route.objects.create(
            operator=operator,
            route_code='T1',
            name='Test Route',
            origin='A',
            destination='B',
        )

        FavouriteRoute.objects.create(commuter=commuter, route=route)

        with self.assertRaises(IntegrityError):
            FavouriteRoute.objects.create(commuter=commuter, route=route)
