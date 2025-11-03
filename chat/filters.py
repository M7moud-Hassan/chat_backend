from django_filters import rest_framework as filters
from chat.models import Room
from django.utils.translation import gettext_lazy as _

class RoomFilter(filters.FilterSet):
    TYPE_ROOM_CHOICES = [
        ('b', _('Buyers')),
        ('g', _('General')),
        ('s', _('Seller')),
    ]

    type_roomt = filters.ChoiceFilter(
        choices=TYPE_ROOM_CHOICES,
        method='filter_type_roomt',
        label=_('Room Type')
    )

    class Meta:
        model = Room
        fields = ['type_roomt','assign_to']

    def filter_type_roomt(self, queryset, name, value):
        user = self.request.user

        if value == 'b':
            return queryset.filter(type_roomt='b').exclude(owner=user)
        elif value == 's':
            return queryset.filter(type_roomt='b', owner=user)
        elif value == 'g':
            return queryset.filter(type_roomt='g')

        return queryset