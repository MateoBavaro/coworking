from decimal import Decimal
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.mail import EmailMultiAlternatives, send_mail
from django.db import models
from django.template.loader import render_to_string
from django.utils import timezone
from clientes.models import Cliente
from espacios.models import Espacio


class Reserva(models.Model):
    ESTADO_CHOICES = [
        ('confirmada', 'Confirmada'),
        ('cancelada', 'Cancelada'),
        ('completada', 'Completada'),
    ]

    cliente = models.ForeignKey(
        Cliente, on_delete=models.CASCADE, related_name='reservas'
    )
    espacio = models.ForeignKey(
        Espacio, on_delete=models.CASCADE, related_name='reservas'
    )
    fecha_inicio = models.DateTimeField()
    fecha_fin = models.DateTimeField()
    estado = models.CharField(
        max_length=20, choices=ESTADO_CHOICES, default='confirmada'
    )
    creado_el = models.DateTimeField(auto_now_add=True)

    @property
    def duracion_horas(self) -> Decimal:
        if not self.fecha_inicio or not self.fecha_fin:
            return Decimal('0.00')
        segundos = (self.fecha_fin - self.fecha_inicio).total_seconds()
        return Decimal(str(round(segundos / 3600, 2)))

    @property
    def costo_total(self) -> Decimal:
        if not self.espacio_id:
            return Decimal('0.00')
        return (self.duracion_horas * self.espacio.precio_por_hora).quantize(
            Decimal('0.01')
        )

    def cancelar(self):
        if self.estado == 'cancelada':
            raise ValidationError('La reserva ya se encuentra cancelada.')
        if self.estado == 'completada':
            raise ValidationError('No se puede cancelar una reserva completada.')
        self.estado = 'cancelada'
        self.save()

        if getattr(self.cliente, 'email', None):
            inicio_local = timezone.localtime(self.fecha_inicio)
            fin_local = timezone.localtime(self.fecha_fin)

            asunto = f'Cancelación de Reserva #{self.pk} - {self.espacio.nombre}'
            mensaje_texto = (
                f'Hola {self.cliente.nombre}, te informamos que tu reserva '
                f'en Co-Working UTN ha sido cancelada:\n\n'
                f'Datos de la reserva cancelada:\n'
                f'• Reserva N°: #{self.pk}\n'
                f'• Espacio: {self.espacio.nombre}\n'
                f'• Inicio: {inicio_local.strftime("%d/%m/%Y %H:%M")}\n'
                f'• Fin: {fin_local.strftime("%d/%m/%Y %H:%M")}\n'
                f'• Duración: {self.duracion_horas} hs\n'
                f'• Costo estimado: ${self.costo_total}\n\n'
                f'Si necesitás reprogramar tu turno, podés volver a reservar '
                f'cuando quieras.'
            )

            contexto = {
                'cliente_nombre': self.cliente.nombre,
                'cliente_dni': self.cliente.dni,
                'cliente_email': self.cliente.email,
                'cliente_telefono': self.cliente.telefono,
                'reserva_id': self.pk,
                'espacio_nombre': self.espacio.nombre,
                'fecha_inicio': inicio_local.strftime('%d/%m/%Y %H:%M'),
                'fecha_fin': fin_local.strftime('%d/%m/%Y %H:%M'),
                'duracion_horas': self.duracion_horas,
                'costo_total': self.costo_total,
                'estado': self.get_estado_display(),
            }

            html_contenido = render_to_string(
                'reservas/email_cancelacion_reserva.html', contexto
            )

            correo = EmailMultiAlternatives(
                subject=asunto,
                body=mensaje_texto,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[self.cliente.email],
            )
            correo.attach_alternative(html_contenido, 'text/html')
            correo.send(fail_silently=True)

    @classmethod
    def actualizar_finalizadas(cls):
        return cls.objects.filter(
            estado='confirmada',
            fecha_fin__lt=timezone.now(),
        ).update(estado='completada')

    def clean(self):
        super().clean()

        # 1. Validar fechas lógicas
        if (
            self.fecha_inicio
            and self.fecha_fin
            and self.fecha_fin <= self.fecha_inicio
        ):
            raise ValidationError({
                'fecha_fin': (
                    'La fecha de fin debe ser posterior a la fecha de inicio.'
                )
            })

        # 2. Evitar crear reservas nuevas en el pasado
        if not self.pk and self.fecha_inicio and self.fecha_inicio < timezone.now():
            raise ValidationError({
                'fecha_inicio': (
                    'No se puede crear una reserva en una fecha u horario pasado.'
                )
            })

        # Las siguientes validaciones aplican solo si la reserva va a quedar confirmada
        if self.estado == 'confirmada':
            # 3. Validar disponibilidad del espacio
            if self.espacio_id and not self.espacio.disponible:
                raise ValidationError({
                    'espacio': 'Este espacio no se encuentra disponible para reservar.'
                })

            # 4. Validar solapamiento de horarios en el mismo espacio
            if self.espacio_id and self.fecha_inicio and self.fecha_fin:
                reservas_solapadas = Reserva.objects.filter(
                    espacio=self.espacio,
                    estado='confirmada',
                    fecha_inicio__lt=self.fecha_fin,
                    fecha_fin__gt=self.fecha_inicio,
                )

                if self.pk:
                    reservas_solapadas = reservas_solapadas.exclude(pk=self.pk)

                if reservas_solapadas.exists():
                    raise ValidationError({
                        'espacio': (
                            'El espacio ya está reservado en el horario'
                            ' seleccionado.'
                        )
                    })

    def save(self, *args, **kwargs):
        es_nueva = self.pk is None
        self.full_clean()
        super().save(*args, **kwargs)

        if es_nueva and getattr(self.cliente, 'email', None):
            inicio_local = timezone.localtime(self.fecha_inicio)
            fin_local = timezone.localtime(self.fecha_fin)

            asunto = f'Confirmación de Reserva #{self.pk} - {self.espacio.nombre}'
            mensaje_texto = (
                f'Hola {self.cliente.nombre}, tu reserva fue confirmada '
                f'en Co-Working UTN:\n\n'
                f'Datos de la reserva:\n'
                f'• Reserva N°: #{self.pk}\n'
                f'• Espacio: {self.espacio.nombre}\n'
                f'• Inicio: {inicio_local.strftime("%d/%m/%Y %H:%M")}\n'
                f'• Fin: {fin_local.strftime("%d/%m/%Y %H:%M")}\n'
                f'• Duración: {self.duracion_horas} hs\n'
                f'• Costo Total: ${self.costo_total}\n\n'
                f'Datos del cliente:\n'
                f'• Nombre: {self.cliente.nombre}\n'
                f'• DNI: {self.cliente.dni}\n'
                f'• Email: {self.cliente.email}\n'
                f'• Teléfono: {self.cliente.telefono}\n'
            )

            contexto = {
                'cliente_nombre': self.cliente.nombre,
                'cliente_dni': self.cliente.dni,
                'cliente_email': self.cliente.email,
                'cliente_telefono': self.cliente.telefono,
                'reserva_id': self.pk,
                'espacio_nombre': self.espacio.nombre,
                'fecha_inicio': inicio_local.strftime('%d/%m/%Y %H:%M'),
                'fecha_fin': fin_local.strftime('%d/%m/%Y %H:%M'),
                'duracion_horas': self.duracion_horas,
                'costo_total': self.costo_total,
                'estado': self.get_estado_display(),
            }

            html_contenido = render_to_string(
                'reservas/email_confirmacion_reserva.html', contexto
            )

            correo = EmailMultiAlternatives(
                subject=asunto,
                body=mensaje_texto,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[self.cliente.email],
            )
            correo.attach_alternative(html_contenido, 'text/html')
            correo.send(fail_silently=True)

    def __str__(self):
        return f'Reserva #{self.pk} - {self.cliente.nombre} en {self.espacio.nombre}'