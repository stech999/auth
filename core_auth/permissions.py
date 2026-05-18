# core_auth/permissions.py

from rest_framework import permissions
from .models import User, Role, Permission, UserRole, RolePermission

class HasPermission(permissions.BasePermission):
    """
    Проверяет, имеет ли пользователь указанное разрешение.
    """
    def __init__(self, permission_name):
        self.permission_name = permission_name
        super().__init__()

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False

        user_roles = request.user.user_roles.all()
        for user_role in user_roles:
            for role_permission in user_role.role.role_permissions.all():
                if role_permission.permission.name == self.permission_name:
                    return True
        return False

    def has_object_permission(self, request, view, obj):
        
        return True 
