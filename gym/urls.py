from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register('lessons', views.LessonViewSet, basename='lesson')
router.register('classes', views.ClassViewSet, basename='class')
router.register('appointments', views.AppointmentViewSet, basename='appointment')

urlpatterns = [
    path('', include(router.urls)),
    path('checkin', views.CheckInView.as_view(), name='checkin-externo')
]