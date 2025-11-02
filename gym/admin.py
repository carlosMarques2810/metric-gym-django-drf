from django.contrib import admin
from .models import  Lesson, Class, Appointment

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('nome', 'capacidade', 'duracao_minutes', 'ativo')
    list_filter = ('ativo',)
    search_fields = ('nome',)
    filter_horizontal = ('personais',)

@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = ('aula', 'personal', 'dia_da_semana', 'hora_inicio', 'hora_fim', 'ativo')
    list_filter = ('dia_da_semana', 'ativo', 'personal', 'aula')
    search_fields = ('aula__nome', 'personal__user__username')
    autocomplete_fields = ['aula', 'personal']
    fieldsets = (
        (None, {
            'fields': ('aula', 'personal', 'ativo')
        }),
        ('Horário', {
            'fields': ('dia_da_semana', 'hora_inicio', 'hora_fim')
        }),
    )
    readonly_fields = ('hora_fim',)

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('cliente', 'tipo', 'aula_ou_personal', 'data', 'hora_inicio', 'status')
    list_filter = ('status', 'tipo', 'data', 'personal', 'horario__aula')
    search_fields = (
        'cliente__user__username',
        'cliente__user__first_name',
        'personal__user__username',
        'horario__aula__nome'
    )
    autocomplete_fields = ['cliente', 'horario', 'personal']
    fieldsets = (
        (None, {
            'fields': ('cliente', 'status', 'tipo')
        }),
        ('Detalhes do Serviço', {
            'fields': ('horario', 'personal')
        }),
        ('Data e Hara', {
            'fields': ('data', 'hora_inicio', 'hora_fim')
        }),
    )
    readonly_fields = ('tipo',)

    def aula_ou_personal(self, obj):
        if obj.tipo == Appointment.TipoAgendamento.AULA_EM_GRUPO and obj.horario:
            return obj.horario.aula
        elif obj.tipo == Appointment.TipoAgendamento.SESSAO_INDIVIDUAL and obj.personal:
            return obj.personal
        return '-'
    
    aula_ou_personal.short_description = 'Aula / Personal'
    list_select_related = ('cliente__user', 'horario__aula', 'personal__user')