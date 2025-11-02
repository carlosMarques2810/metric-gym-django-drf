from rest_framework.permissions import BasePermission
from .models import Profile

class IsAdminOrManager(BasePermission):
    message = 'Apenas Gerentes ou Administradores podem executar esta ação.'
    def has_permission(self, request, view):
        if not request.user or not hasattr(request.user, 'perfil'):
            return False
        return request.user.perfil.role in [Profile.Roles.GERENTE, Profile.Roles.ADMINISTRATIVO]