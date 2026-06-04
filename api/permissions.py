from rest_framework import permissions


class IsAutorOrReadOnly(permissions.BasePermission):
    """Odczyt dla wszystkich, modyfikacja tylko dla autora ankiety."""

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.autor == request.user
