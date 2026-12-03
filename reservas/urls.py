from django.urls import path
from .views import cancelar_reserva, crear_reserva, lista_reservas
from . import views

urlpatterns = [
    path('', lista_reservas, name='lista_reservas'),
    path('nueva/', crear_reserva, name='crear_reserva'),
    path('cancelar/<int:reserva_id>/', cancelar_reserva, name='cancelar_reserva'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/exportar-csv/', views.exportar_reporte_csv, name='exportar_reporte_csv'),
]