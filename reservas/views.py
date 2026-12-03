from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ReservaForm
from .models import Reserva


def crear_reserva(request):
    if request.method == 'POST':
        form = ReservaForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                form.save()
            messages.success(request, '¡Reserva creada exitosamente!')
            return redirect('lista_reservas')
    else:
        form = ReservaForm()

    return render(request, 'reservas/crear_reserva.html', {'form': form})


def lista_reservas(request):
    Reserva.actualizar_finalizadas()
    reservas = Reserva.objects.select_related('cliente', 'espacio').order_by(
        '-fecha_inicio'
    )
    return render(
        request, 'reservas/lista_reservas.html', {'reservas': reservas}
    )


def cancelar_reserva(request, reserva_id):
    reserva = get_object_or_404(Reserva, id=reserva_id)
    if request.method == 'POST':
        try:
            reserva.cancelar()
        except ValidationError as error:
            messages.error(request, error.messages[0])
        else:
            messages.warning(
                request, f'La reserva #{reserva.id} fue cancelada.'
            )
    return redirect('lista_reservas')


def dashboard(request):
    Reserva.actualizar_finalizadas()

    reservas_validas = Reserva.objects.filter(estado__in=['confirmada', 'completada'])

    total_reservas = Reserva.objects.count()
    confirmadas_count = Reserva.objects.filter(estado='confirmada').count()
    completadas_count = Reserva.objects.filter(estado='completada').count()
    canceladas_count = Reserva.objects.filter(estado='cancelada').count()

    por_espacio = (
        reservas_validas.values('espacio__nombre')
        .annotate(cantidad=Count('id'))
        .order_by('-cantidad', 'espacio__nombre')
    )

    contexto = {
        'total_reservas': total_reservas,
        'confirmadas_count': confirmadas_count,
        'completadas_count': completadas_count,
        'canceladas_count': canceladas_count,
        'por_espacio': por_espacio,
    }
    return render(request, 'reservas/dashboard.html', contexto)