# LittleLemonAPI/permissions.py

from rest_framework import permissions


class IsOwner(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object to edit it.
    """
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request
        if request.method in permissions.SAFE_METHODS:
            return True

        # Write permissions are only allowed to the owner
        return obj.user == request.user


class IsManager(permissions.BasePermission):
    """
    Custom permission to only allow managers to access certain views.
    """
    def has_permission(self, request, view):
        return request.user.groups.filter(name='Manager').exists()


class IsDeliveryCrew(permissions.BasePermission):
    """
    Custom permission to only allow delivery crew to access certain views.
    """
    def has_permission(self, request, view):
        return request.user.groups.filter(name='Delivery crew').exists()


class IsManagerOrDeliveryCrew(permissions.BasePermission):
    """
    Custom permission to allow managers and delivery crew.
    """
    def has_permission(self, request, view):
        return request.user.groups.filter(name__in=['Manager', 'Delivery crew']).exists()