from django.db import models
from django.contrib.auth import get_user_model
from django.conf import settings 
from django.utils import timezone
from datetime import timedelta

def user_profile_picture_path(instance, filename):
    return f'users/{instance.user.id}/foto_perfil/{filename}'

class Profile(models.Model):
    class Roles(models.TextChoices):
        CLIENTE =  'CLIENTE', 'Cliente'
        PERSONAL = 'PERSONAL', 'Personal'
        ADMINISTRATIVO = 'ADMIN', 'Administrativo'
        GERENTE = 'GERENTE', 'Gerente'

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='perfil',
        verbose_name='Usuário do Sistema'
    )
    role =  models.CharField(
        max_length=15,
        choices=Roles.choices,
        default=Roles.CLIENTE,
        verbose_name='Tipo de Usuário'
    )
    telefone = models.CharField(
        max_length=20,
        blank=True,
        null=True
    )
    data_nascimento = models.DateField(
        blank=True,
        null=True,
        verbose_name='Data de Nascimento'
    )
    foto_perfil = models.ImageField(
        upload_to=user_profile_picture_path,
        blank=True,
        null=True,
        verbose_name='Foto de Perfil'
    )
    ativo = models.BooleanField(default=True)
    data_criacao = models.DateTimeField(auto_now_add=True)
    data_atualizacao = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username

    class Meta:
        db_table = 'perfil'
        verbose_name = 'Perfil'
        verbose_name_plural = 'Perfis'
        ordering = ['user__first_name', 'user__last_name']

class Plan(models.Model):
    nome = models.CharField(
        max_length=100,
        unique=True,
        verbose_name='Nome do Plano'
    )
    descricao = models.TextField(
        blank=True,
        null=True,
        verbose_name='Dsecrição'
    )
    preco = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        verbose_name='Preço Mansal (R$)'
    )
    duracao_dias = models.IntegerField(
        default=30,
        verbose_name='Ciclo de Faturamento (em dias)'
    )
    # Campos de regras de permissões
    permite_agendamento_aulas = models.BooleanField(
        default=False,
        verbose_name='Permite agendar aulas em grupos?',
        help_text='Se marcado, clientes deste plano podem agendar aulas com Spinnig, Yoga, etc.'
    )
    inclui_modulo_nutricional = models.BooleanField(
        default=False,
        verbose_name='Inclui acesso ao módulo de nutrição?',
        help_text='Se marcado, clientes deste plano podem usar a diário alimentar'
    )
    creditos_personal_mensal = models.PositiveIntegerField(
        default=0,
        verbose_name='Créditos de sessaõ com Personal (Por clico)',
        help_text='Número de sessões com Personal Trainer incluídas no plano a cada ciclo.'
    )
    ativo = models.BooleanField(
        default=True,
        verbose_name='Plano está ativo?',
        help_text='Planos inativos não aparecerão para novas assinaturas.'
    )

    def __str__(self):
        return self.nome

    class Meta:
        db_table = 'plano'
        verbose_name = 'Plano'
        verbose_name_plural = 'Planos'
        ordering = ['preco']

class Subscription(models.Model):
    class Status(models.TextChoices):
        ATIVA = 'ATIVA', 'Ativa'
        CANCELADA = 'CANCELADA', 'Cancelada'
        VENCIDA = 'VENCIDA', 'Vencida'

    cliente = models.ForeignKey(
        Profile, 
        on_delete=models.SET_NULL,
        null=True,
        related_name='assinaturas',
        limit_choices_to={'role': Profile.Roles.choices},
        verbose_name='Cliente'
    )
    plano = models.ForeignKey(
        Plan,
        on_delete=models.PROTECT,
        related_name='assinaturas',
        verbose_name='Plano'
    )
    data_inicio = models.DateField(
        default=timezone.now,
        verbose_name='Data de Início'
    )
    data_fim = models.DateField(
        verbose_name='Data de Fim',
        blank=True,
        help_text='Será calculado automaticamente se deixado em branco.'
    )
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.ATIVA
    )

    def save(self, *args, **kwargs):
        if not self.pk and not self.data_fim:
            if self.plano and self.data_inicio:
                self.data_fim = self.data_inicio + timedelta(days=self.plano.duracao_dias)
        return super().save(*args, **kwargs)

    @property
    def is_active(self):
        if not self.data_fim:
            return False
        return self.data_fim >= timezone.now().date() and self.status == self.Status.ATIVA

    def __str__(self):
        cliente_nome = str(self.cliente) if self.cliente else 'Cliente Deletado'
        return f'{cliente_nome} - {self.plano.nome} (Vence em: {self.data_fim.strftime("%d/%m/%Y")})'
    
    class Meta:
        db_table = 'assinatura'
        verbose_name = 'Assinatura'
        verbose_name_plural = 'Assinturas'
        ordering = ['-data_fim']