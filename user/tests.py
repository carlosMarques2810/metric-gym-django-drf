from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from django.contrib.auth import get_user_model
from .models import Profile

User = get_user_model()

class UserRegisterTest(APITestCase):
    def setUp(self):
        self.url = reverse('auth_register')
        self.user_data = {
            'username': "novo_cliente",
            'email': "cliente@teste.com",
            'password': "SenhaForte123!",
            'password2': "SenhaForte123!",
            'first_name': "Novo",
            'last_name': "Cliente",
            'role': Profile.Roles.CLIENTE,
            'telefone': "92912345678"
        }
    def test_of_the_first_register_is_from_a_manager(self):
        response = self.client.post(self.url, self.user_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(Profile.objects.count(), 1)

        created_user = User.objects.get(username=self.user_data['username'])
        self.assertEqual(created_user.first_name, self.user_data['first_name'])
        self.assertEqual(created_user.perfil.role, Profile.Roles.GERENTE)
        self.assertEqual(created_user.perfil.telefone, self.user_data['telefone'])

    def test_an_admin_does_not_create_other_admins_or_managers(self):
        # Criando o gernte e autenticando.
        self.client.post(self.url, self.user_data, format='json')
        manager = User.objects.get(username=self.user_data['username'])
        self.client.force_authenticate(user=manager)

        # Criando o admin e autenticando.
        self.user_data['username'] = "novo_admin"
        self.user_data['email'] = "admin@teste.com"
        self.user_data['role'] = Profile.Roles.ADMINISTRATIVO
        self.client.post(self.url, self.user_data, format='json')
        admin = User.objects.get(username=self.user_data['username'])
        self.client.force_authenticate(user=admin)

        # Craindo um segundo admin e autenticando.
        self.user_data['username'] = "novo_admin2"
        self.user_data['email'] = "admin2@teste.com"
        self.user_data['role'] = Profile.Roles.ADMINISTRATIVO
        response = self.client.post(self.url, self.user_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(User.objects.count(), 2)
        
class PermissionTests(APITestCase):
    def setUp(self):
    #Criando os perfis de testes.
       self.manager_user = User.objects.create_user(
           username='gerente.test',
           password='pwd_gerente'
       )
       Profile.objects.create(
           user=self.manager_user,
           role=Profile.Roles.GERENTE
       )

       self.client_user = User.objects.create_user(
           username='cliente.test',
           password='pwd_cliente'
       )
       Profile.objects.create(
           user=self.client_user,
           role=Profile.Roles.CLIENTE
       )

       self.url = reverse('profile-list')

    def test_client_cannot_access_admin_profile_list(self):
        self.client.force_authenticate(user=self.client_user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(response.data['detail'], 'Apenas Gerentes ou Administradores podem executar esta ação.')

    def test_manager_can_access_admin_profile_list(self):
        self.client.force_authenticate(user=self.manager_user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)