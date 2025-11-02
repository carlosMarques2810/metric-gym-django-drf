from rest_framework.permissions import BasePermission
from django.conf import settings

class HasCheckInAPIKey(BasePermission):
    message = 'Chave da API inválida ou ausente para check-in externo.'
    def has_permission(self, request, view):
        sent_key = request.headers.get('X-API-KEY')
        expected_key = settings.CHECKIN_API_KEY

        import hmac
        return expected_key is not None and sent_key is not None and hmac.compare_digest(sent_key, expected_key)