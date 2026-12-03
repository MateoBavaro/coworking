from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.http import HttpResponse
from .forms import ReservaForm
from .models import Reserva
from decimal import Decimal
import csv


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

    reservas_validas = list(
        Reserva.objects.filter(estado__in=['confirmada', 'completada'])
        .select_related('espacio')
    )

    ingresos_totales = sum(
        (r.costo_total for r in reservas_validas), Decimal('0.00')
    )

    total_reservas = Reserva.objects.count()
    confirmadas_count = Reserva.objects.filter(estado='confirmada').count()
    completadas_count = Reserva.objects.filter(estado='completada').count()
    canceladas_count = Reserva.objects.filter(estado='cancelada').count()

    resumen_espacios = {}
    for r in reservas_validas:
        nombre = r.espacio.nombre
        if nombre not in resumen_espacios:
            resumen_espacios[nombre] = {
                'espacio__nombre': nombre,
                'cantidad': 0,
                'ingresos': Decimal('0.00'),
            }
        resumen_espacios[nombre]['cantidad'] += 1
        resumen_espacios[nombre]['ingresos'] += r.costo_total

    por_espacio = sorted(
        resumen_espacios.values(),
        key=lambda item: (item['ingresos'], item['cantidad']),
        reverse=True,
    )

    contexto = {
        'ingresos_totales': ingresos_totales,
        'total_reservas': total_reservas,
        'confirmadas_count': confirmadas_count,
        'completadas_count': completadas_count,
        'canceladas_count': canceladas_count,
        'por_espacio': por_espacio,
    }
    return render(request, 'reservas/dashboard.html', contexto)


def exportar_reporte_csv(request):
    Reserva.actualizar_finalizadas()

    reservas = (
        Reserva.objects.filter(estado__in=['confirmada', 'completada'])
        .select_related('cliente', 'espacio')
        .order_by('-fecha_inicio')
    )

    response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
    response['Content-Disposition'] = 'attachment; filename="reporte_coworking_utn.csv"'

    writer = csv.writer(response, delimiter=';')
    writer.writerow([
        'Reserva ID',
        'Cliente',
        'DNI',
        'Espacio',
        'Fecha Inicio',
        'Fecha Fin',
        'Duracion (hs)',
        'Estado',
        'Costo Total ($)',
    ])

    for r in reservas:
        writer.writerow([
            r.pk,
            r.cliente.nombre,
            r.cliente.dni,
            r.espacio.nombre,
            r.fecha_inicio.strftime('%d/%m/%Y %H:%M'),
            r.fecha_fin.strftime('%d/%m/%Y %H:%M'),
            str(r.duracion_horas).replace('.', ','),
            r.get_estado_display(),
            str(r.costo_total).replace('.', ','),
        ])

    return response