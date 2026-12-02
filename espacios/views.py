from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from .models import Espacio


def lista_espacios(request):
    ver_todos = request.GET.get('ver_todos') == '1'
    if ver_todos:
        espacios = Espacio.objects.all().order_by('nombre')
    else:
        espacios = Espacio.objects.filter(disponible=True).order_by('nombre')

    return render(
        request,
        'espacios/lista_espacios.html',
        {'espacios': espacios, 'ver_todos': ver_todos},
    )


def dar_de_baja_espacio(request, espacio_id):
    espacio = get_object_or_404(Espacio, id=espacio_id)
    if request.method == 'POST':
        try:
            espacio.dar_de_baja()
        except ValidationError as error:
            messages.error(request, error.messages[0])
        else:
            messages.warning(
                request, f'El espacio "{espacio.nombre}" fue dado de baja.'
            )
    return redirect('lista_espacios')