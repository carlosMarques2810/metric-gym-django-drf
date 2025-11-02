from rest_framework.test import APITestCase
from rest_framework import status
from user.models import Profile
from .models import Appointment, CheckIn
from user.models import Plan, Subscription
from django.urls import reverse
from django.contrib.auth import get_user_model
from datetime import time
from django.utils import timezone
from django.conf import settings
from decouple import config
from django.utils import timezone
from datetime import timedelta

User = get_user_model()
TEST_CHECKIN_API_KEY="test_secret_key_12345"

class CheckInTest(APITestCase):
    def setUp(self):
        self.client_user = User.objects.create_user(username='cliente.check', password='pwd')
        self.cliente = Profile.objects.create(user=self.client_user, role=Profile.Roles.CLIENTE)
        basic_plan = Plan.objects.create(
            nome='Plano básico',
            preco=50,
            duracao_dias=30,
            inclui_modulo_nutricional=False
        )
        Subscription.objects.create(
            cliente=self.cliente,
            plano=basic_plan,
            data_inicio=timezone.now().date(),
            data_fim=timezone.now().date() + timedelta(days=30),
            status=Subscription.Status.ATIVA
        )
        self.url = reverse('checkin-externo')

        settings.CHECKIN_API_KEY = TEST_CHECKIN_API_KEY
    
    def test_chekin_success_with_valid_key_and_client(self):
        checkin_data = {'cliente_id': self.cliente.id}
        headers = {'X-API-KEY': TEST_CHECKIN_API_KEY}
        response = self.client.post(self.url, checkin_data, format='json', headers=headers)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(CheckIn.objects.first().cliente, self.cliente)

    def test_checkin_fail_with_invalid_key(self):
        checkin_data = {'cliente_id': self.cliente.id}
        headers = {'X-API-KEY': 'chave_errada'}
        response = self.client.post(self.url, checkin_data, format='json', headers=headers)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(CheckIn.objects.count(), 0)

    def test_checkin_fail_with_unvalid_cliente_id(self):
        checkin_data = {'cliente_id': 9999}
        headers = {'X-API-KEY': TEST_CHECKIN_API_KEY}
        response = self.client.post(self.url, checkin_data, format='json', headers=headers)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(CheckIn.objects.count(), 0)

class AgendamentConflictTest(APITestCase):
    def setUp(self):
        self.personal_user = User.objects.create_user(
            username='personal.joao',
            password='pwd'
        )
        self.personal = Profile.objects.create(
            user=self.personal_user,
            role=Profile.Roles.PERSONAL
        )

        self.client_user = User.objects.create_user(
            username='cliente.maria',
            password='pwd'
        )
        self.cliente = Profile.objects.create(
            user=self.client_user,
            role=Profile.Roles.CLIENTE
        )

        self.today = timezone.now().date()
        self.url = reverse('appointment-list')
        self.client.force_authenticate(user=self.client_user)

    def test_create_first_valid_session(self):
        valid_data = {
            "personal_id": self.personal.id,
            "data": self.today,
            "hora_inicio": time(14,0),
            "hora_fim": time(15,0)
        }
        response = self.client.post(self.url, valid_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Appointment.objects.count(), 1)
        self.assertEqual(Appointment.objects.first().personal, self.personal)

    def test_prevent_conflicting_session(self):
        Appointment.objects.create(
            cliente=self.cliente,
            personal=self.personal,
            data=self.today,
            hora_inicio=time(10,0),
            hora_fim=time(11,0),
            tipo=Appointment.TipoAgendamento.SESSAO_INDIVIDUAL
        )
        conflict_data = {
            "personal_id": self.personal.id,
            "data": self.today,
            "hora_inicio": time(10,30),
            "hora_fim": time(11,30)
        }
        response = self.client.post(self.url, conflict_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(Appointment.objects.count(), 1)
        self.assertIn("O personal ja possui um agendamento conflitante neste horário.", str(response.data))
        
    def test_allow_non_conflicting_session(self):
        Appointment.objects.create(
            cliente=self.cliente,
            personal=self.personal,
            data=self.today,
            hora_inicio=time(10,0),
            hora_fim=time(11,0),
            tipo=Appointment.TipoAgendamento.SESSAO_INDIVIDUAL
        )
        non_conflict_data = {
            "personal_id": self.personal.id,
            "data": self.today,
            "hora_inicio": time(14,0),
            "hora_fim": time(15,0)
        }
        response = self.client.post(self.url, non_conflict_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Appointment.objects.count(), 2)