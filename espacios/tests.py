from decimal import Decimal
from django.core.exceptions import ValidationError
from django.test import TestCase
from .models import Espacio


class EspacioModelTests(TestCase):
    # --- Casos válidos ---

    def test_crear_espacio_valido_y_str(self):
        espacio = Espacio.objects.create(
            nombre='Sala Beta',
            tipo='sala',
            capacidad=8,
            precio_por_hora=Decimal('3500.00'),
        )
        self.assertTrue(espacio.disponible)
        self.assertEqual(
            str(espacio), 'Sala Beta - Sala de Reuniones ($3500.00/h)'
        )

    def test_baja_logica_disponible_false(self):
        espacio = Espacio.objects.create(
            nombre='Escritorio 1',
            tipo='escritorio',
            capacidad=1,
            precio_por_hora=Decimal('1200.00'),
        )
        espacio.disponible = False
        espacio.save()
        espacio.refresh_from_db()

        self.assertFalse(espacio.disponible)
        self.assertEqual(Espacio.objects.count(), 1)

    # --- Casos inválidos (invariantes de negocio) ---

    def test_rechaza_nombre_solo_espacios(self):
        with self.assertRaises(ValidationError):
            Espacio.objects.create(
                nombre='   ',
                tipo='oficina',
                capacidad=4,
                precio_por_hora=Decimal('5000.00'),
            )

    def test_rechaza_capacidad_cero(self):
        with self.assertRaises(ValidationError):
            Espacio.objects.create(
                nombre='Oficina Norte',
                tipo='oficina',
                capacidad=0,
                precio_por_hora=Decimal('5000.00'),
            )

    def test_rechaza_precio_cero_o_negativo(self):
        for precio_invalido in (Decimal('0.00'), Decimal('-500.00')):
            with self.subTest(precio=precio_invalido):
                with self.assertRaises(ValidationError):
                    Espacio.objects.create(
                        nombre='Sala Sur',
                        tipo='sala',
                        capacidad=6,
                        precio_por_hora=precio_invalido,
                    )