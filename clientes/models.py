import re
from django.core.exceptions import ValidationError
from django.db import models



class Cliente(models.Model):
    nombre = models.CharField(max_length=100)
    dni = models.CharField(max_length=10, unique=True)
    email = models.EmailField(unique=True)
    telefono = models.CharField(max_length=20)
    activo = models.BooleanField(default=True)

    def dar_de_baja(self):
        if not self.activo:
            raise ValidationError('El cliente ya se encuentra dado de baja.')
        if self.reservas.filter(estado='confirmada').exists():
            raise ValidationError(
                'No se puede dar de baja un cliente con reservas confirmadas.'
            )
        self.activo = False
        self.save()

    def clean(self):
        super().clean()
        errores = {}

        if self.nombre:
            nombre_limpio = ' '.join(self.nombre.strip().split())
            if not nombre_limpio:
                errores['nombre'] = 'El nombre no puede estar vacío.'
            elif not re.fullmatch(r"[A-Za-zÁÉÍÓÚáéíóúÑñÜü\s'-]+", nombre_limpio):
                errores['nombre'] = (
                    'El nombre solo puede contener letras, espacios, guiones o apóstrofos.'
                )
            else:
                self.nombre = nombre_limpio.title()

        if self.dni:
            if not self.dni.isdigit():
                errores['dni'] = 'El DNI debe contener solo números.'
            elif len(self.dni) not in (7, 8):
                errores['dni'] = 'El DNI debe tener 7 u 8 dígitos.'

        if errores:
            raise ValidationError(errores)

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.nombre} (DNI {self.dni})'