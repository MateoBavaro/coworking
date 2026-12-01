from datetime import timedelta
from decimal import Decimal
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone
from espacios.models import Espacio
from reservas.models import Reserva
from .models import Cliente


class ClienteModelTests(TestCase):
    # --- Casos válidos ---

    def test_crear_cliente_valido_y_normalizacion_nombre(self):
        cliente = Cliente.objects.create(
            nombre='  ana   maría  ',
            dni='30123456',
            email='ana@ejemplo.com',
            telefono='2215551234',
        )
        self.assertTrue(cliente.activo)
        self.assertEqual(cliente.nombre, 'Ana María')
        self.assertEqual(str(cliente), 'Ana María (DNI 30123456)')

    def test_dar_de_baja_cliente_sin_reservas_activas(self):
        cliente = Cliente.objects.create(
            nombre='Juan López',
            dni='28111222',
            email='juan@ejemplo.com',
            telefono='2215559876',
        )
        cliente.dar_de_baja()
        cliente.refresh_from_db()

        self.assertFalse(cliente.activo)
        self.assertEqual(Cliente.objects.count(), 1)

    # --- Casos inválidos (validaciones de datos) ---

    def test_rechaza_nombre_invalido(self):
        for nombre_invalido in ('   ', 'Ana123', 'Juan@Perez'):
            with self.subTest(nombre=nombre_invalido):
                with self.assertRaises(ValidationError):
                    Cliente.objects.create(
                        nombre=nombre_invalido,
                        dni='30123456',
                        email='test@ejemplo.com',
                        telefono='2215551234',
                    )

    def test_rechaza_dni_invalido(self):
        for dni_invalido in ('123456', '123456789', '3012345A'):
            with self.subTest(dni=dni_invalido):
                with self.assertRaises(ValidationError):
                    Cliente.objects.create(
                        nombre='Pedro Gómez',
                        dni=dni_invalido,
                        email='pedro@ejemplo.com',
                        telefono='2215551234',
                    )

    # --- Casos inválidos (integridad y baja lógica) ---

    def test_rechaza_baja_si_tiene_reserva_confirmada(self):
        cliente = Cliente.objects.create(
            nombre='Lucía Fernández',
            dni='32444555',
            email='lucia@ejemplo.com',
            telefono='2215550000',
        )
        espacio = Espacio.objects.create(
            nombre='Sala Gamma',
            tipo='sala',
            capacidad=4,
            precio_por_hora=Decimal('2000.00'),
        )
        inicio = timezone.now() + timedelta(days=1)
        Reserva.objects.create(
            cliente=cliente,
            espacio=espacio,
            fecha_inicio=inicio,
            fecha_fin=inicio + timedelta(hours=2),
        )

        with self.assertRaises(ValidationError):
            cliente.dar_de_baja()

        cliente.refresh_from_db()
        self.assertTrue(cliente.activo)

    def test_rechaza_dar_de_baja_cliente_ya_inactivo(self):
        cliente = Cliente.objects.create(
            nombre='Carlos Ruiz',
            dni='25666777',
            email='carlos@ejemplo.com',
            telefono='2215553333',
        )
        cliente.dar_de_baja()

        with self.assertRaises(ValidationError):
            cliente.dar_de_baja()