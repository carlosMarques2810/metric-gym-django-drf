from rest_framework.permissions import BasePermission
from django.utils import timezone
from user.models import Profile, Subscription

class HasNutritionAccess(BasePermission):
    message = 'Seu plano atual não inclui acesso ao módulo de nutrição.'
    def has_permission(self, request, view):
        if not request.user.is_authenticated or not hasattr(request.user, 'perfil'):
            return False
        
        perfil = request.user.perfil 
        if perfil.role in [Profile.Roles.GERENTE, Profile.Roles.ADMINISTRATIVO]:
            return True
        
        if perfil.role == Profile.Roles.CLIENTE:
            active_subscription = Subscription.objects.filter(
                cliente=perfil,
                status=Subscription.Status.ATIVA,
                data_fim__gte=timezone.now().date()
            ).first()

            if active_subscription:
                return active_subscription.plano.inclui_modulo_nutricional
            
            return False