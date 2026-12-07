
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet
from django_filters.rest_framework import DjangoFilterBackend

from advertisements import permissions
from advertisements.filters import AdvertisementFilter
from advertisements.models import Advertisement, AdvertisementStatusChoices, Favorite
from advertisements.permissions import IsOwnerOrReadOnly
from advertisements.serializers import AdvertisementSerializer
from django.db.models import Q
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from rest_framework.throttling import AnonRateThrottle, UserRateThrottle

class AdvViewSet(ModelViewSet):
    queryset = Advertisement.objects.all()
    serializer_class = AdvertisementSerializer
    permission_classes = [IsOwnerOrReadOnly]
    throttle_classes = [AnonRateThrottle, UserRateThrottle]
    filter_backends = [DjangoFilterBackend]
    filterset_class = AdvertisementFilter

    def get_queryset(self):
        user = self.request.user
        if user.is_authenticated:
            if user.is_staff:
                return Advertisement.objects.all()  # админ видит всё
            return Advertisement.objects.filter( # обычный юзер видит только свои и не черновики
                Q(status=AdvertisementStatusChoices.DRAFT, creator=user) | # Q(...) — способ соединять условия через И/ИЛИ/НЕ. Оба условия внутри одного Q соединяются через И.
                ~Q(status=AdvertisementStatusChoices.DRAFT) # Тильда ~ — это оператор отрицания для Q: «НЕ (статус равен DRAFT)», то есть «всё, что не черновик».
            ) # A | B — «или»: запись попадёт в результат, если верно хотя бы одно из условий;
        # аноним: только не-черновики
        return Advertisement.objects.exclude(status=AdvertisementStatusChoices.DRAFT) # exclude(...) — «все, КРОМЕ подходящих»  обратное  filter(...)

    def perform_create(self, serializer):
        serializer.save(creator=self.request.user) # привязка к юзеру, чтобы другие не могли заходить

    #detail решает, на что именно действует ваш экшен: на один конкретный объект или на весь список сразу. DRF по этому флагу строит URL и решает, передавать ли в метод значение pk
    #Маршрут строится по шаблону: /<префикс>/<pk>/<имя_метода>(имя функции)/, то есть в вашем случае /Adv/<pk>/favorite/. Значение pk из URL попадает в аргумент pk метода
    @action(detail=True, methods=['POST'], # @action —регистрирует метод вьюсета как отдельный маршрут
            permission_classes=[IsAuthenticated]) # permission_classes — классы разрешений, которые будут проверяться перед вызовом метода.
    def favorite(self, request, pk=None): # Поведение POST
        """Добавить объявление в избранное: POST /adv/<id>/favorite/"""
        advertisement = self.get_object() # get_object — метод DRF, который возвращает объект по pk из URL. detail=True
        if advertisement.creator == request.user:
            return Response(
                {'detail': 'Нельзя добавить своё объявление в избранное.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        Favorite.objects.get_or_create(user=request.user, advertisement=advertisement)
        return Response({'detail': 'Добавлено в избранное.'}, status=status.HTTP_201_CREATED)

    @favorite.mapping.delete #Декоратор @favorite.mapping.delete привязывает второй метод DELETE к HTTP-методу на том же маршруте, что уже создал @action для favorite.
    def remove_favorite(self, request, pk=None):
        Favorite.objects.filter(user=request.user, advertisement_id=pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    #detail=False — действие над коллекцией. Маршрут строится без id: /<префикс>/<имя_метода>/, то есть /Adv/favorites/. В метод не передаётся никакого pk.
    @action(detail=False, methods=['GET'],
            permission_classes=[IsAuthenticated])
    def favorites(self, request):
        """Список избранных текущего пользователя: GET /adv/favorites/"""
        queryset = Advertisement.objects.filter(favorited_by__user=request.user)
        queryset = self.filter_queryset(queryset)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)