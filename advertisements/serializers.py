from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from advertisements.models import Advertisement, AdvertisementStatusChoices


class AdvertisementSerializer(serializers.ModelSerializer):
    creator = serializers.ReadOnlyField(source='creator.username')
    created_at = serializers.DateTimeField(format='%Y-%m-%d', read_only=True)
    updated_at = serializers.DateTimeField(format='%Y-%m-%d', read_only=True)

    class Meta:
        model = Advertisement
        fields = ['id', 'title', 'description', 'status', 'creator',
                  'created_at', 'updated_at']

    def validate(self, attrs):
        user = self.context['request'].user

        # какой статус будет у объявления в итоге:
        if 'status' in attrs:
            new_status = attrs['status']
        elif self.instance:
            new_status = self.instance.status  # PATCH без статуса — остаётся прежний
        else:
            new_status = AdvertisementStatusChoices.OPEN  # дефолт модели при создании

        if new_status == AdvertisementStatusChoices.OPEN:
            qs = Advertisement.objects.filter(
                creator=user, status=AdvertisementStatusChoices.OPEN
            )
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)  # при редактировании не считаем себя

            if qs.count() >= 10:
                raise serializers.ValidationError(
                    'Нельзя иметь больше 10 открытых объявлений. '
                    'Закройте существующие, чтобы создать новые.'
                )
        return attrs