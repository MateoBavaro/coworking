from django.contrib import messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from .forms import ClienteForm
from .models import Cliente


def lista_clientes(request):
    ver_todos = request.GET.get('ver_todos') == '1'
    if ver_todos:
        clientes = Cliente.objects.all().order_by('nombre')
    else:
        clientes = Cliente.objects.filter(activo=True).order_by('nombre')

    return render(
        request,
        'clientes/lista_clientes.html',
        {'clientes': clientes, 'ver_todos': ver_todos},
    )


def crear_cliente(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '¡Cliente registrado con éxito!')
            return redirect('lista_clientes')
    else:
        form = ClienteForm()

    return render(request, 'clientes/crear_cliente.html', {'form': form})


def dar_de_baja_cliente(request, cliente_id):
    cliente = get_object_or_404(Cliente, id=cliente_id)
    if request.method == 'POST':
        try:
            cliente.dar_de_baja()
        except ValidationError as error:
            messages.error(request, error.messages[0])
        else:
            messages.warning(
                request, f'El cliente {cliente.nombre} fue dado de baja.'
            )
    return redirect('lista_clientes')