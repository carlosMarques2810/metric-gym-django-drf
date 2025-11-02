from django.contrib import admin
from .models import MealLog, FoodLog

class FoodLogInLine(admin.TabularInline):
    model = FoodLog
    fields = (
        'nome', 
        'quantidade_gramas',
        'calorias',
        'proteinas',
        'carboidratos',
        'gorduras'
    )
    extra = 1
    readonly_fields = ('calorias', 'proteinas', 'carboidratos', 'gorduras')

@admin.register(MealLog)
class MealLogAdmin(admin.ModelAdmin):
    list_display = ('cliente', 'tipo', 'data_hora')
    list_filter = ('tipo', 'data_hora', 'cliente')
    search_fields = ('cliente__user__username', 'cliente__user__first_name')
    inlines = [FoodLogInLine]
    autocomplete_fields = ['cliente']
    fields = ('cliente', 'tipo', 'foto_url')
    readonly_fields = ('data_hora',)

@admin.register(FoodLog)
class FoodLogAdmin(admin.ModelAdmin):
    list_display = ('nome', 'refeicao', 'quantidade_gramas', 'calorias')
    list_filter = ('refeicao__cliente',)
    search_fields = ('nome', 'refeicao__cliente__user__username')
    autocomplete_fields = ['refeicao']