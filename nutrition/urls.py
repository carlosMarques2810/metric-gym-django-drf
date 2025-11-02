from rest_framework.routers import DefaultRouter
from django.urls import path, include
from . import views

router = DefaultRouter()
router.register('meals', views.MealLogViewSet, basename='meal')
router.register('foods', views.FoodLogViewSet, basename='food')

urlpatterns = [
    path('', include(router.urls)),
    path('analyze-image/', views.AnalyzeFoodImageView.as_view(), name='analyze-food-image')
]