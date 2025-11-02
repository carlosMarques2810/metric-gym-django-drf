from django.contrib.auth import get_user_model
from rest_framework import viewsets, generics
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import UserSerializer, MyTokenObtainPairSerilaizer, RegisterSerializer, ProfileSerializer, PlanSerializer, SubscriptionSerializer
from .permissions import IsAdminOrManager
from .models import Profile, Plan, Subscription

User = get_user_model()

# Sessão de Usuário
class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all().order_by('username')
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated, IsAdminOrManager]

class ProfileViewSet(viewsets.ModelViewSet):
    queryset = Profile.objects.select_related('user').all().order_by('user__first_name')
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated, IsAdminOrManager]

class UserProfileView(generics.RetrieveAPIView):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user.perfil
    
class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = RegisterSerializer

    def get_permissions(self):
        if not User.objects.filter(is_superuser=True).exists():
            permission_classes = [AllowAny]
        else:
            permission_classes = [IsAuthenticated, IsAdminOrManager]

        return [p() for p in permission_classes]

class LoginView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerilaizer

# Sessão plano
class PlanViewSet(viewsets.ModelViewSet):
    queryset = Plan.objects.all().order_by('preco')
    serializer_class = PlanSerializer
    permission_classes = [IsAuthenticated, IsAdminOrManager]

# Sessão assinatura
class SubscriptionViewSet(viewsets.ModelViewSet):
    queryset = Subscription.objects.select_related('cliente__user', 'plano').all()
    serializer_class = SubscriptionSerializer
    permission_classes = [IsAuthenticated, IsAdminOrManager]