from rest_framework import viewsets, generics, serializers
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import CheckIn, Lesson, Class, Appointment
from .serializers import CheckInSerializer, LessonSerializer, ClassSerializer, AppointmentSerializer
from user.permissions import IsAdminOrManager
from .permissions import HasCheckInAPIKey

class CheckInView(generics.CreateAPIView):
    queryset = CheckIn.objects.none()
    serializer_class = CheckInSerializer
    permission_classes = [HasCheckInAPIKey]

    def perform_create(self, serializer):
        cliente_profile = serializer.validated_data['cliente']
        if not cliente_profile.assinaturas.exists():
            raise serializers.ValidationError({"error": 'Clinete não possui assinatura ativa.'})
        
        return serializer.save()
    
class LessonViewSet(viewsets.ModelViewSet):
    queryset = Lesson.objects.prefetch_related('personais').all().order_by('nome')
    serializer_class = LessonSerializer
    permission_classes = [IsAuthenticated, IsAdminOrManager]

class ClassViewSet(viewsets.ModelViewSet):
    queryset = Class.objects.select_related('aula', 'personal__user').all()
    serializer_class = ClassSerializer
    permission_classes = [IsAuthenticated, IsAdminOrManager]

class AppointmentViewSet(viewsets.ModelViewSet):
    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'perfil') and user.perfil.role in ['GERENTE', 'ADMINISTRATIVO']:
            return Appointment.objects.select_related('cliente__user', 'horario__aula', 'personal__user').all()
        
        return Appointment.objects.filter(cliente=user.perfil).select_related('cliente__user', 'horario__aula', 'personal__user')

    def perform_create(self, serializer):
        serializer.save(cliente=self.request.user.perfil)