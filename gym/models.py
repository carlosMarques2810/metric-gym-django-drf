from django.db import models
from user.models import Profile
from django.utils import timezone

class CheckIn(models.Model):
    cliente = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        limit_choices_to={'role': Profile.Roles.CLIENTE},
        related_name='checkins',
        verbose_name='Cliente'
    )
    data_hora = models.DateTimeField(
        default=timezone.now,
        verbose_name='Data e Hora de Check-in',
    )

    class Meta:
        verbose_name = 'Check-in'
        verbose_name_plural = 'Check-ins'
        ordering = ['-data_hora']

class Lesson(models.Model):
    nome = models.CharField(
        max_length=100,
        unique=True,
        verbose_name='Nome da aula'
    )
    descricao = models.TextField(
        blank=True,
        null=True,
        verbose_name='Descrição'
    )
    capacidade = models.PositiveBigIntegerField(
        verbose_name='Capacidade máxima de Alunos',
    )
    duracao_minutes = models.PositiveIntegerField(
        verbose_name='Duração (em minutos)'
    )
    personais = models.ManyToManyField(
        Profile,
        limit_choices_to={'role': Profile.Roles.PERSONAL},
        related_name='aulas',
        verbose_name='Personais qualificados'
    )
    ativo = models.BooleanField(
        default=True,
        verbose_name='Aula está ativa?',
        help_text='Aulas inativas não aparecerão na grade para agendamentos'
    )
    
    def __str__(self):
        return self.nome

    class Meta:
        db_table = 'aula'
        verbose_name = 'Tipo de Aula'
        verbose_name_plural = 'Tipos de aulas'
        ordering = ['nome']

class Class(models.Model):
    class DiaDaSemana(models.IntegerChoices):
        SEGUNDA = 1, 'Segunda-feira'
        TERCA = 2, 'Terça-feira'
        QUARTA = 3, 'Quarta-feira'
        QUINTA = 4, 'Quinta-feira'
        SEXTA = 5, 'Sexta-feira'
        SABADO = 6, 'Sábado'
        DOMINGO = 7, 'Domingo'

    aula = models.ForeignKey(
        Lesson,
        on_delete=models.CASCADE,
        related_name='horarios',
        verbose_name='Tipo de Aula'
    )
    personal = models.ForeignKey(
        Profile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'role': Profile.Roles.PERSONAL},
        related_name='horarios',
        verbose_name='Personal Responsável'
    )
    dia_da_semana = models.IntegerField(
        choices=DiaDaSemana.choices,
        verbose_name='Dia da Semana'
    )
    hora_inicio = models.TimeField(
        verbose_name='Harário de Início'
    )
    hora_fim = models.TimeField(
        verbose_name='Horário de Fim',
        blank=True,
        help_text='Será calculado automaticamente se deixado em branco.'
    )
    ativo = models.BooleanField(
        default=True,
        verbose_name='Horário ativo?'
    )

    def save(self, *args, **kwargs):
        if not self.hora_fim and self.hora_inicio and self.aula:
            inicio_datetime = timezone.datetime.combine(timezone.now().date(), self.hora_inicio)
            fim_datetime = inicio_datetime + timezone.timedelta(minutes=self.aula.duracao_minutes)
            self.hora_fim = fim_datetime.time()
        return super().save(*args, **kwargs)
    
    def __str__(self):
        return f'{self.aula.nome} - {self.get_dia_da_semana_display()} às {self.hora_inicio.strftime("%H:%M")}'

    class Meta:
        db_table = 'turma'
        verbose_name = 'Horário de Aula'
        verbose_name_plural = 'Horários de Aulas'
        ordering = ['dia_da_semana', 'hora_inicio']
        unique_together = ['aula', 'dia_da_semana', 'hora_inicio']

class Appointment(models.Model):
    class TipoAgendamento(models.TextChoices):
        AULA_EM_GRUPO = 'GRUPO', 'Aula em Grupo'
        SESSAO_INDIVIDUAL = 'INDIVIDUAL', 'Sessaõ Individual'
    
    class StatusAgendamento(models.TextChoices):
        AGENDADO = 'AGENDADO', 'Agendado'
        CONCLUIDO = 'CONCLUIDO', 'Concluído'
        CANCELADO = 'CANCELADO', 'Cancelado'
        FALTOU = 'FALTOU', 'Faltou (no-show)'

    cliente = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        limit_choices_to={'role': Profile.Roles.CLIENTE},
        related_name='agendamentos'
    )
    # Compo para a aula em grupos, null ser objetivo for uma sessão individual com persnal.
    horario = models.ForeignKey(
        Class,
        on_delete=models.CASCADE,
        related_name='agendamentos',
        null=True,
        blank=True,
        verbose_name='Horário da Turma'
    )
    # Campo para a sessão avulsa com um Personal, null se o objetivo for a aula em grupo.
    personal = models.ForeignKey(
        Profile, 
        on_delete=models.SET_NULL,
        null=True,
        limit_choices_to={'role': Profile.Roles.PERSONAL},
        related_name='Sessoes_agendadas'
    )
    tipo = models.CharField(
        max_length=15,
        choices=TipoAgendamento.choices,
        default=TipoAgendamento.AULA_EM_GRUPO,
    )
    status = models.CharField(
        max_length=15,
        choices=StatusAgendamento.choices,
        default=StatusAgendamento.AGENDADO
    )
    data = models.DateField(
        verbose_name='Data do Agendamento'
    )
    hora_inicio = models.TimeField(
        verbose_name='Hora de Início'
    )
    hora_fim = models.TimeField(
        verbose_name='Hora de Fim'
    )

    def __str__(self):
        tipo_str = self.get_tipo_display()
        return f'{tipo_str} de {self.cliente} em {self.data.strftime("%d/%m/%Y")} às {self.hora_inicio.strftime("%H:%M")}'
    
    class Meta:
        db_table = 'agendamento'
        verbose_name = 'Agendamento'
        verbose_name_plural = 'Agendamentos'
        ordering = ['data', 'hora_inicio']
        unique_together = ['cliente', 'data', 'hora_inicio']