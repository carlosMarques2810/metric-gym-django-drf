from user.models import Profile
from .models import Lesson, Class, Appointment, CheckIn
from rest_framework import serializers
from user.serializers import ProfileSerializer

# Serializers auxiliares
class ProfileNameSerializer(serializers.ModelSerializer):
    nome_completo = serializers.CharField(
        source='user.get_full_name',
        read_only=True
    )
    class Meta:
        model = Profile
        fields = ['id', 'nome_completo']

class LessonNameSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lesson
        fields = ['id', 'nome']

class CheckInSerializer(serializers.ModelSerializer):
    cliente = ProfileSerializer(read_only=True)
    cliente_id = serializers.PrimaryKeyRelatedField(
        queryset=Profile.objects.filter(role=Profile.Roles.CLIENTE),
        source='cliente',
        write_only=True,
        label='ID do CLiente'
    )
    class Meta:
        model = CheckIn
        fields = ['id', 'cliente_id', 'cliente', 'data_hora']
        read_only_fields = ['id', 'data_hora']

# Serializers principais
class LessonSerializer(serializers.ModelSerializer):
    personais = ProfileNameSerializer(many=True, read_only=True)
    class Meta:
        model = Lesson
        fields = [
            'id',
            'nome',
            'descricao',
            'capacidade',
            'duracao_minutes',
            'personais',
            'ativo'
        ]

class ClassSerializer(serializers.ModelSerializer):
    aula = LessonNameSerializer(read_only=True)
    personal = ProfileNameSerializer(read_only=True)
    dia_da_semana_display = serializers.CharField(
        source='get_dia_da_semana_display',
        read_only=True
    )
    aula_id = serializers.PrimaryKeyRelatedField(
        queryset=Lesson.objects.filter(ativo=True),
        source='aula',
        write_only=True,
        label='ID da aula'
    )
    personal_id = serializers.PrimaryKeyRelatedField(
        queryset=Profile.objects.filter(role=Profile.Roles.PERSONAL),
        source='personal',
        write_only=True,
        label='ID do Personal'
    )

    class Meta:
        model = Class
        fields = [
            'id',
            'aula',
            'aula_id',
            'personal',
            'personal_id',
            'dia_da_semana',
            'dia_da_semana_display',
            'hora_inicio',
            'hora_fim',
            'ativo'
        ]
        read_only_fields = ['hora_fim']

class AppointmentSerializer(serializers.ModelSerializer):
    cliente = ProfileNameSerializer(read_only=True)
    horario = ClassSerializer(read_only=True)
    personal = ProfileNameSerializer(read_only=True)
    tipo_display = serializers.CharField(source='get_tipo_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    horario_id = serializers.PrimaryKeyRelatedField(
        queryset=Class.objects.filter(ativo=True),
        source='horario',
        write_only=True,
        required=False,
        allow_null=True,
        label='ID do Horário da Turma'
    )
    personal_id = serializers.PrimaryKeyRelatedField(
        queryset=Profile.objects.filter(role=Profile.Roles.PERSONAL),
        source='personal',
        write_only=True,
        required=False,
        allow_null=True,
        label='ID do Personal (para sessões individuais)'
    )

    class Meta:
        model = Appointment
        fields = [
            'id',
            'cliente',
            'horario',
            'personal',
            'horario_id',
            'personal_id',
            'tipo',
            'status',
            'tipo_display',
            'status_display',
            'data',
            'hora_inicio',
            'hora_fim'
        ]
        # read_only_fields = ['tipo', 'status', 'hora_inicio', 'hora_fim']
    
    def validate(self, attrs):
        horario = attrs.get('horario')
        personal = attrs.get('personal')
        
        if not horario and not personal:
            raise serializers.ValidationError("Um agendameto deve estar associado a um Horário de Turma ou a um Personal individual.")
        
        if horario and personal:
            raise serializers.ValidationError("Para agendar uma aula em grupo, forneça apenas o ID do Horário. O Personal já está definido nele.")
        
        if not horario and personal:
            agendamento_data = attrs.get('data')
            hora_inicio = attrs.get('hora_inicio')
            hora_fim = attrs.get('hora_fim')

            if not agendamento_data or not hora_inicio or not hora_fim:
                raise serializers.ValidationError("Para sessões individuais, os campos 'data', 'hora_inicio', e 'hora_fim' são obrigatórios.")
            
            conflitos = Appointment.objects.filter(
                personal=personal, 
                data=agendamento_data, 
                hora_inicio__lt=hora_fim,
                hora_fim__gt=hora_inicio
            )

            if self.instance:
                conflitos = conflitos.exclude(pk=self.instance.pk)

            if conflitos.exists():
                raise serializers.ValidationError({"deatil": "O personal ja possui um agendamento conflitante neste horário."})

        return attrs

    def create(self, validated_data):
        horario = validated_data.get('horario')
        if horario:
            validated_data['tipo'] = Appointment.TipoAgendamento.AULA_EM_GRUPO
            validated_data['personal'] = horario.personal
            validated_data['hora_inicio'] = horario.hora_inicio
            validated_data['hora_fim'] = horario.hora_fim
        else:
           validated_data['tipo'] = Appointment.TipoAgendamento.SESSAO_INDIVIDUAL
        
        return super().create(validated_data)