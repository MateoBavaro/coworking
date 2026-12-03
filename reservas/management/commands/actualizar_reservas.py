from django.core.management.base import BaseCommand
from reservas.models import Reserva


class Command(BaseCommand):
    help = 'Marca como completadas las reservas confirmadas cuya fecha de fin ya pasó.'

    def handle(self, *args, **options):
        actualizadas = Reserva.actualizar_finalizadas()
        self.stdout.write(
            self.style.SUCCESS(
                f'Reservas actualizadas a completada: {actualizadas}'
            )
        )