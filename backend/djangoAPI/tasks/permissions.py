from rest_framework import permissions


class IsOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj) -> bool:
        """
        Проверка прав доступа. Если пользователь имеет отношение к задаче,
        то доступ будет разрешён.
        """

        return obj.user == request.user
