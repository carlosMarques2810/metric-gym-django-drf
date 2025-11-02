from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth import get_user_model
from . import models

User = get_user_model()

class ProfileInline(admin.StackedInline):
    model = models.Profile
    can_delete = False
    verbose_name_plural = 'Perfil do Usuário'
    fk_name = 'user'

class CustomUserAdmin(BaseUserAdmin):
    inlines = (ProfileInline,)
    list_display = (
        'username',
        'email',
        'first_name',
        'last_name',
        'is_staff',
        'get_role',
    )
    list_select_related = ('perfil',)

    def get_role(self, instance):
        if hasattr(instance, 'perfil'):
            return instance.perfil.get_role.display()
        return '-'
    
    get_role.short_decription = 'Papel'
    list_display += ('get_role',)

admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)

@admin.register(models.Profile)
class ProfileAdmin(admin.ModelAdmin):
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'telefone')
    list_display = ('__str__', 'role', 'telefone', 'ativo')
    list_filter = ('role', 'ativo')

@admin.register(models.Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = (
        'nome',
        'preco',
        'duracao_dias',
        'permite_agendamento_aulas',
        'inclui_modulo_nutricional',
        'ativo'
    )
    list_filter = ('ativo',)
    search_fields = ('nome',)

@admin.register(models.Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = (
        'cliente',
        'plano',
        'data_inicio',
        'data_fim',
        'status',
        'is_active'
    )
    list_filter = ('status', 'plano', 'data_fim')
    search_fields = (
        'cliente__user__username',
        'cliente__user__first_name',
        'plano__nome'
    )
    readonly_fields = ('data_fim',)
    autocomplete_fields  = ['cliente', 'plano']
    fieldsets = (
        (None, {
            'fields': ('cliente', 'plano', 'status')
        }),
        ('Datas', {
            'fields': ('data_inicio', 'data_fim')
        }),
    )