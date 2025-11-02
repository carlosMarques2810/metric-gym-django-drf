from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.views import APIView
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import IsAuthenticated
from rest_framework.pagination import PageNumberPagination
from .serializers import ImageUploadSerializer, MealLogSerializer, FoodLogSerializer
from .models import MealLog, FoodLog
from .permissions import HasNutritionAccess
from .services.ai_image_nutrition import analyze_image_with_vision
from django.db import transaction

class CustomPagination(PageNumberPagination):
    page_size = 3
    page_size_query_param = "page_size"
    max_page_size = 20

class AnalyzeFoodImageView(APIView):
    parser_classes = (MultiPartParser, FormParser)
    permission_classes = [IsAuthenticated, HasNutritionAccess]
    serializer_class = ImageUploadSerializer

    def post(self, request, *args, **kwargs):
        upload_serializer = self.serializer_class(data=request.data)
        if not upload_serializer.is_valid():
            return Response(upload_serializer.errors, status.HTTP_400_BAD_REQUEST)
        
        image_file = upload_serializer.validated_data['image'].read()
        # Função que analiza as calorias da imagem com IA.
        analysis_result = analyze_image_with_vision(image_content=image_file)
        if analysis_result.get('error'):
            error_status = status.HTTP_503_SERVICE_UNAVAILABLE if "conectar" in analysis_result['error'] else status.HTTP_400_BAD_REQUEST
            return Response(analysis_result, status=error_status)
        # Processar e salva os resultados da IA.
        estimated_foods = analysis_result.get('estimates', [])
        if not estimated_foods:
            return Response({'error': "Nenhum alimento estimado pela IA"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            with transaction.atomic():
                refeicao = MealLog.objects.create(cliente=request.user.perfil, tipo=upload_serializer.validated_data['tipo_refeicao'])
                food_to_create = [
                    FoodLog(
                        refeicao=refeicao, 
                        nome=food.get('item', 'Desconhecido'), 
                        calorias=food.get('approx_calories', 0),
                        proteinas=0,
                        carboidratos=0,
                        gorduras=0
                        )
                        for food in estimated_foods
                    ]
                FoodLog.objects.bulk_create(food_to_create)
        except Exception as e:
            return Response({'error': "Falha ao registrar a refeição."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        # Retornas a refeição criada 
        return Response(MealLog(refeicao).data, status=status.HTTP_201_CREATED)

class MealLogViewSet(viewsets.ModelViewSet):
    serializer_class = MealLogSerializer
    permission_classes = [IsAuthenticated, HasNutritionAccess]
    pagination_class = CustomPagination
    
    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'perfil') and user.perfil.role in ['GERENTE', 'ADMINISTRATIVO']:
            return MealLog.objects.select_related('cliente__user').all()
        
        return MealLog.objects.filter(cliente=user.perfil)

    def perform_create(self, serializer):
        return serializer.save(cliente=self.request.user.perfil)
    
class FoodLogViewSet(viewsets.ModelViewSet):
    serializer_class = FoodLogSerializer
    permission_classes = [IsAuthenticated, HasNutritionAccess]

    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'perfil') and user.perfil.role in ['GERENTE', 'ADMINISTRATIVO']:
            return FoodLog.objects.select_related('refeicao__cliente__user').all()

        return FoodLog.objects.filter(refeicao__cliente=user.perfil)

    def perform_create(self, serializer):
        refeicao = serializer.validated_data['refeicao']
        if refeicao.cliente != self.request.user.perfil:
            raise PermissionDenied("Você não tem permissão para adicionar alimentos a esta refeição.")
        
        serializer.save()