from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from user.models import Profile, Plan, Subscription
from .models import MealLog

User = get_user_model()

class utritionAccessPermissionTest(APITestCase):
    def setUp(self):
        self.client_user = User.objects.create_user(
            username='cliente.carlos',
            password='pwd'
        )
        self.cliente = Profile.objects.create(
            user=self.client_user,
            role=Profile.Roles.CLIENTE
        )
        self.basic_plan = Plan.objects.create(
            nome='Plano básico',
            preco=50,
            duracao_dias=30,
            inclui_modulo_nutricional=False
        )
        self.performace_plan = Plan.objects.create(
            nome='Plano Perfomace',
            preco=150,
            duracao_dias=30,
            inclui_modulo_nutricional=True
        )
        self.basic_subscription = Subscription.objects.create(
            cliente=self.cliente,
            plano=self.basic_plan,
            data_inicio=timezone.now().date(),
            data_fim=timezone.now().date() + timedelta(days=30),
            status=Subscription.Status.ATIVA
        )
        self.url = reverse('meal-list')
        self.client.force_authenticate(user=self.client_user)

    def test_access_denied_for_client_with_basic_plan(self):
        meal_data = {"tipo": MealLog.TipoRefeicao.ALMOCO}
        response = self.client.post(self.url, meal_data, formt='json')
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(MealLog.objects.count(), 0)
        self.assertEqual(response.data['detail'], 'Seu plano atual não inclui acesso ao módulo de nutrição.')

    def test_access_allowed_after_plan_upgrade(self):
        self.basic_subscription.plano = self.performace_plan
        self.basic_subscription.save()
        meal_data = {"tipo": MealLog.TipoRefeicao.ALMOCO}
        response = self.client.post(self.url, meal_data, formt='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(MealLog.objects.count(), 1)
        self.assertEqual(MealLog.objects.first().cliente, self.cliente)