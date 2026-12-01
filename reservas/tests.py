from datetime import timedelta
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone
from clientes.models import Cliente
from espacios.models import Espacio
from .forms import ReservaForm
from .models import Reserva


class ReservaModelYFormTests(TestCase):
    def setUp(self):
        self.cliente = Cliente.objects.create(
            nombre='Ana Pérez',
            dni='30123456',
            email='ana@ejemplo.com',
            telefono='2215551234',
        )
        self.espacio = Espacio.objects.create(
            nombre='Sala Alpha',
            tipo='sala',
            capacidad=6,
            precio_por_hora=Decimal('2500.00'),
        )
        self.inicio = timezone.now() + timedelta(days=1, hours=2)
        self.fin = self.inicio + timedelta(hours=3)

    # --- Casos válidos ---

    def test_crear_reserva_valida_y_calculos(self):
        reserva = Reserva.objects.create(
            cliente=self.cliente,
            espacio=self.espacio,
            fecha_inicio=self.inicio,
            fecha_fin=self.fin,
        )
        self.assertEqual(reserva.estado, 'confirmada')
        self.assertEqual(reserva.duracion_horas, Decimal('3.00'))
        self.assertEqual(reserva.costo_total, Decimal('7500.00'))

    def test_cancelar_reserva_baja_logica(self):
        reserva = Reserva.objects.create(
            cliente=self.cliente,
            espacio=self.espacio,
            fecha_inicio=self.inicio,
            fecha_fin=self.fin,
        )
        reserva.cancelar()
        reserva.refresh_from_db()
        self.assertEqual(reserva.estado, 'cancelada')
        self.assertEqual(Reserva.objects.count(), 1)  # Persiste en historial

    def test_reservar_mismo_horario_si_anterior_fue_cancelada(self):
        reserva1 = Reserva.objects.create(
            cliente=self.cliente,
            espacio=self.espacio,
            fecha_inicio=self.inicio,
            fecha_fin=self.fin,
        )
        reserva1.cancelar()

        reserva2 = Reserva.objects.create(
            cliente=self.cliente,
            espacio=self.espacio,
            fecha_inicio=self.inicio,
            fecha_fin=self.fin,
        )
        self.assertEqual(reserva2.estado, 'confirmada')

    # --- Casos inválidos (invariantes de negocio) ---

    def test_rechaza_fecha_fin_anterior_o_igual_a_inicio(self):
        with self.assertRaises(ValidationError):
            Reserva.objects.create(
                cliente=self.cliente,
                espacio=self.espacio,
                fecha_inicio=self.inicio,
                fecha_fin=self.inicio,
            )

    def test_rechaza_reserva_en_el_pasado(self):
        pasado = timezone.now() - timedelta(hours=2)
        with self.assertRaises(ValidationError):
            Reserva.objects.create(
                cliente=self.cliente,
                espacio=self.espacio,
                fecha_inicio=pasado,
                fecha_fin=pasado + timedelta(hours=1),
            )

    def test_rechaza_espacio_no_disponible(self):
        self.espacio.disponible = False
        self.espacio.save()

        with self.assertRaises(ValidationError):
            Reserva.objects.create(
                cliente=self.cliente,
                espacio=self.espacio,
                fecha_inicio=self.inicio,
                fecha_fin=self.fin,
            )

    def test_rechaza_solapamiento_de_horarios(self):
        Reserva.objects.create(
            cliente=self.cliente,
            espacio=self.espacio,
            fecha_inicio=self.inicio,
            fecha_fin=self.fin,
        )

        # Intento superpuesto parcialmente
        with self.assertRaises(ValidationError):
            Reserva.objects.create(
                cliente=self.cliente,
                espacio=self.espacio,
                fecha_inicio=self.inicio + timedelta(hours=1),
                fecha_fin=self.fin + timedelta(hours=1),
            )

    def test_rechaza_cancelar_reserva_ya_cancelada(self):
        reserva = Reserva.objects.create(
            cliente=self.cliente,
            espacio=self.espacio,
            fecha_inicio=self.inicio,
            fecha_fin=self.fin,
        )
        reserva.cancelar()

        with self.assertRaises(ValidationError):
            reserva.cancelar()

    # --- Formulario ---

    def test_form_oculta_espacios_inactivos(self):
        espacio_baja = Espacio.objects.create(
            nombre='Oficina Cerrada',
            tipo='oficina',
            capacidad=2,
            precio_por_hora=Decimal('4000.00'),
            disponible=False,
        )
        form = ReservaForm()
        espacios_en_form = form.fields['espacio'].queryset
        self.assertIn(self.espacio, espacios_en_form)
        self.assertNotIn(espacio_baja, espacios_en_form)