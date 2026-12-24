from rest_framework import permissions


class IsAuthorOrReadOnly(permissions.BasePermission):
    """Anyone may read a post, but only its author may change or delete it."""

    def has_object_permission(self, request, view, obj):
        # SAFE_METHODS are GET, HEAD and OPTIONS: they never change data.
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.author == request.user
