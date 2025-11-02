from rest_framework import serializers
from .models import MealLog, FoodLog

class FoodListSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodLog
        fields = ['nome', 'calorias']
        read_only_fields = ['nome', 'calorias']

class ImageUploadSerializer(serializers.Serializer):
    image = serializers.ImageField(required=True, label="Arquivo de image")
    tipo_refeicao = serializers.ChoiceField(choices=MealLog.TipoRefeicao.choices, required=True)

class MealLogSerializer(serializers.ModelSerializer):
    cliente = serializers.StringRelatedField(read_only=True)
    tipo_display = serializers.CharField(source='get_tipo_display', read_only=True)
    alimentos = FoodListSerializer(many=True, read_only=True)
    total_calorias = serializers.IntegerField(read_only=True)

    class Meta:
        model = MealLog
        fields = [
            'id',
            'cliente',
            'tipo',
            'tipo_display',
            'data_hora',
            'foto_url',
            'alimentos',
            'total_calorias'
        ]

class FoodLogSerializer(serializers.ModelSerializer):
    refeicao_id = serializers.PrimaryKeyRelatedField(
        queryset=MealLog.objects.all(),
        source='refeicao',
        write_only=True,
        label='ID da Refeicao'
    )

    class Meta:
        model = FoodLog
        fields = [
            'id',
            'refeicao_id',
            'nome',
            'quantidade_gramas',
            'calorias',
            'proteinas',
            'carboidratos',
            'gorduras'
        ]