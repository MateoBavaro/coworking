from django.core.exceptions import ValidationError
from django.db import models


class Espacio(models.Model):
    TIPO_CHOICES = [
        ('escritorio', 'Escritorio Individual'),
        ('sala', 'Sala de Reuniones'),
        ('oficina', 'Oficina Privada'),
    ]

    nombre = models.CharField(max_length=100)
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    capacidad = models.PositiveIntegerField()
    precio_por_hora = models.DecimalField(max_digits=10, decimal_places=2)
    disponible = models.BooleanField(default=True)

    def clean(self):
        super().clean()
        errores = {}

        if self.nombre and not self.nombre.strip():
            errores['nombre'] = 'El nombre no puede estar vacío.'

        if self.capacidad is not None and self.capacidad < 1:
            errores['capacidad'] = 'La capacidad debe ser al menos de 1 persona.'

        if self.precio_por_hora is not None and self.precio_por_hora <= 0:
            errores['precio_por_hora'] = 'El precio por hora debe ser mayor a 0.'

        if errores:
            raise ValidationError(errores)

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.nombre} - {self.get_tipo_display()} (${self.precio_por_hora}/h)'

    
    def dar_de_baja(self):
        if not self.disponible:
            raise ValidationError('El espacio ya se encuentra dado de baja.')
        if self.reservas.filter(estado='confirmada').exists():
            raise ValidationError(
                'No se puede dar de baja un espacio con reservas confirmadas.'
            )
        self.disponible = False
        self.save()