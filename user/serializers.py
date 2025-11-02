from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth import get_user_model
from user.models import Profile, Plan, Subscription

# Sessão Profile

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email']

class ProfileSerializer(serializers.ModelSerializer):
    user = UserSerializer()

    class Meta:
        model = Profile
        fields = ['id', 'user', 'role', 'telefone', 'data_nascimento', 'foto_perfil', 'ativo']

    def update(self, instance, validated_data):
        user_data = validated_data.pop('user', {})
        user_serializers = UserSerializer(instance.user, data=user_data, partil=True)
        if user_serializers.is_valid(raise_exception=True):
            user_serializers.save()
        return super().update(instance, validated_data)

class RegisterSerializer(serializers.ModelSerializer):
    password2 = serializers.CharField(
        style={'input_type': 'password'},
        write_only=True,
        label='Confirmação de senha'
    )
    role = serializers.ChoiceField(
        choices=Profile.Roles.choices,
        write_only=True,
        label='Papel'
    )
    telefone = serializers.CharField(
        required=False,
        allow_blank=True,
        write_only=True,
        label='Telefone'
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password2', 'first_name', 'last_name', 'role', 'telefone']
        extra_kwargs = {'password': {'write_only': True}}

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError('E-mail inválido.')
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['password2']:
            raise serializers.ValidationError({'password': "As senhas não coincidem."})
        
        request = self.context.get('request')
        user = getattr(request, 'user')
        user_role = user.perfil.role if  hasattr(user, 'perfil') else None
        role = attrs['role']

        if User.objects.filter(is_superuser=True).exists() and user_role == Profile.Roles.ADMINISTRATIVO and (role == Profile.Roles.ADMINISTRATIVO or role == Profile.Roles.GERENTE):
            raise serializers.ValidationError({'role': "O administrativo não podem criar outro ADMIN ou GERENTE"})

        return attrs
    
    def create(self, validated_data):
        perfil_data = {
            'role': validated_data.pop('role'),
            'telefone': validated_data.pop('telefone', None)
        }
        validated_data.pop('password2')
        if not User.objects.filter(is_superuser=True).exists():
            perfil_data['role'] = Profile.Roles.GERENTE
            user = User.objects.create_superuser(**validated_data)
        else:
            user = User.objects.create_user(**validated_data)

        Profile.objects.create(user=user, **perfil_data)

        return User

class MyTokenObtainPairSerilaizer(TokenObtainPairSerializer): 
    def validate(self, attrs):
        data = super().validate(attrs)
        perfil_serializer = ProfileSerializer(self.user.perfil)
        data['user'] = perfil_serializer.data
        return data

# Sessão Plano

class PlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = [
            'id',
            'nome',
            'descricao',
            'preco',
            'duracao_dias',
            'permite_agendamento_aulas',
            'inclui_modulo_nutricional',
            'creditos_personal_mensal',
            'ativo'
        ]

# Sessão de assinatura
class SubscriptionSerializer(serializers.ModelSerializer):
    cliente = ProfileSerializer(read_only=True)
    plano = PlanSerializer(read_only=True)
    cliente_id = serializers.PrimaryKeyRelatedField(
        queryset=Profile.objects.filter(role=Profile.Roles.CLIENTE),
        source='cliente',
        write_only=True,
        label='ID do Cliente'
    )
    plano_id = serializers.PrimaryKeyRelatedField(
        queryset=Plan.objects.all(),
        source='plano',
        write_only=True,
        label='ID do plano'
    )
    class Meta:
        model = Subscription
        fields = ['id', 'cliente', 'plano', 'cliente_id', 'plano_id', 'data_inicio', 'data_fim', 'status', 'is_active']
        read_only_fields = ['data_fim', 'is_active']