from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsOwnerOrReadOnly(BasePermission):
    message = 'Редактировать и удалять объявление может только его автор.'

    # Вызывается для ВСЕХ запросов, включая list и create
    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:  # GET, HEAD, OPTIONS — читать можно всем
            return True
        # создавать/редактировать/удалять — только авторизованным
        return bool(request.user and request.user.is_authenticated)

    # Вызывается только для конкретного объекта (retrieve/update/destroy)
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        # редактировать и удалять может ТОЛЬКО автор объявления
        return request.user.is_staff or obj.creator == request.user