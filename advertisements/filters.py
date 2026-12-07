from advertisements.models import AdvertisementStatusChoices, Advertisement
from django_filters import rest_framework as filters

class AdvertisementFilter(filters.FilterSet):
    """Фильтры для объявлений."""

    created_at = filters.DateTimeFromToRangeFilter()  # ?created_at_after=...&created_at_before=...
    status = filters.ChoiceFilter(choices=AdvertisementStatusChoices.choices)  # ?status=OPEN

    class Meta:
        model = Advertisement
        fields = ['status', 'created_at','creator']