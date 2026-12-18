
from django.db import models
from django.contrib.auth.models import User


class Commuter(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='commuter_profile'
    )

    phone_number = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )

    bus_stops = models.ManyToManyField(
        'routes.BusStop',
        through='SavedStop',
        related_name='saved_by_commuters',
        blank=True
    )

    favourite_routes = models.ManyToManyField(
        'routes.Route',
        through='FavouriteRoute',
        related_name='saved_by_commuters',
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.username


class SavedStop(models.Model):

    commuter = models.ForeignKey(
        Commuter,
        on_delete=models.CASCADE,
        related_name='saved_stops'
    )

    bus_stop = models.ForeignKey(
        'routes.BusStop',
        on_delete=models.CASCADE,
        related_name='commuter_saved_stops'
    )

    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['commuter', 'bus_stop'],
                name='unique_saved_stop_per_commuter'
            )
        ]

    def __str__(self):
        return f"{self.commuter} - {self.bus_stop}"


class FavouriteRoute(models.Model):

    commuter = models.ForeignKey(
        Commuter,
        on_delete=models.CASCADE,
        related_name='saved_favourite_routes',
    )

    route = models.ForeignKey(
        'routes.Route',
        on_delete=models.CASCADE,
        related_name='commuter_favourites',
    )

    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['commuter', 'route'],
                name='unique_favourite_route_per_commuter',
            )
        ]

    def __str__(self):
        return f"{self.commuter} - {self.route}"
