from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_clientes, name='lista_clientes'),
    path('nuevo/', views.crear_cliente, name='crear_cliente'),
    path('baja/<int:cliente_id>/', views.dar_de_baja_cliente, name='dar_de_baja_cliente'),
]