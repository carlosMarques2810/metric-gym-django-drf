from django.db import models
from user.models import Profile

class MealLog(models.Model):
    class TipoRefeicao(models.TextChoices):
        CAFE_DA_MANHA = 'CAFE', 'Café'
        ALMOCO = 'ALMOCO', 'Almoço'
        JANTAR = 'JANTAR', 'Jantar'
        LANCHE = 'LANCHE', 'Lanche'
        PRE_TRIENO = 'PRE_TREINO', 'Pré-treino'
        POS_TREINO = 'POD_TREINO', 'Pós-traino'

    cliente = models.ForeignKey(
        Profile,
        on_delete=models.CASCADE,
        limit_choices_to={'role': Profile.Roles.CLIENTE},
        related_name='refeicoes'
    )
    tipo = models.CharField(
        max_length=14,
        choices=TipoRefeicao.choices,
        verbose_name='Tipo de refeição'
    )
    data_hora =  models.DateTimeField(
        auto_now_add=True,
        verbose_name='Date e hora do registro'
    )
    foto_url = models.URLField(
        blank=True,
        null=True,
        verbose_name='URL da foto analizada'
    )

    @property
    def total_calorias(self):
        return self.alimentos.aggregate(total=models.Sum('calorias'))['total'] or 0

    def __str__(self):
        return f'{self.get_tipo_display()} de {self.cliente} em {self.data_hora.strftime("%d/%m/%Y %H:%M")}'
    
    class Meta:
        db_table = 'registro_refeicao'
        verbose_name = 'Registro de refeição'
        verbose_name_plural = 'Registros de Refeições'
        ordering = ['-data_hora']

class FoodLog(models.Model):
    refeicao = models.ForeignKey(
        MealLog,
        on_delete=models.CASCADE,
        related_name='alimentos',
        verbose_name='Refeições'
    )
    nome = models.CharField(
        max_length=200,
        verbose_name='Nome do alimento',
    )
    quantidade_gramas = models.DecimalField(
        max_digits=7, 
        decimal_places=2,
        verbose_name='Quantidade (g)'
    )
    calorias = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        verbose_name='Calorias (kcal)'
    )
    proteinas = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        verbose_name='Proteinas (g)'
    )
    carboidratos = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        verbose_name='Carboidratos (g)'
    )
    gorduras = models.DecimalField(
        max_digits=7,
        decimal_places=2,
        verbose_name='Gorduras (g)'
    )

    def __str__(self):
        return f'{self.quantidade_gramas}g de {self.nome}'
    
    class Meta:
        db_table = 'alimento_registrado'
        verbose_name = 'Alimentos'
        verbose_name_plural = 'Alimentos Registrados'
        ordering = ['-refeicao__data_hora']