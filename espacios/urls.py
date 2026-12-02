from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_espacios, name='lista_espacios'),
    path('baja/<int:espacio_id>/', views.dar_de_baja_espacio, name='dar_de_baja_espacio'),
]