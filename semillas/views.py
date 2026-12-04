from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Semilla, Cliente, Pedido, DetallePedido
from .forms import SemillaForm, ClienteForm, CompraForm

def inicio(request):
    return render(request, 'paginas/inicio.html')

def nosotros(request):
    return render(request, 'paginas/nosotros.html')


def obtener_cliente(request):
    return Cliente.objects.filter(usuario=request.user.username).first()


def es_gestor(request):
    return request.user.username != '' and obtener_cliente(request) is None


def semillas(request):
    semillas = Semilla.objects.all()
    return render(request, 'semilla/index.html', {'semillas': semillas, 'gestor': es_gestor(request)})

@login_required
def crear(request):
    if not es_gestor(request):
        return redirect('semillas')
    semilla = SemillaForm(request.POST or None, request.FILES or None)
    if semilla.is_valid():
        semilla.save()
        return redirect('semillas')
    return render(request, 'semilla/crear.html', {'formulario': semilla})

@login_required
def editar(request, id):
    if not es_gestor(request):
        return redirect('semillas')
    semilla = Semilla.objects.get(id=id)
    formulario = SemillaForm(request.POST or None, request.FILES or None, instance=semilla)
    if formulario.is_valid() and request.POST:
        formulario.save()
        return redirect('semillas')
    return render(request, 'semilla/editar.html', {'formulario': formulario})

@login_required
def eliminar(request, id):
    if not es_gestor(request):
        return redirect('semillas')
    semilla = Semilla.objects.get(id=id)
    # una semilla que ya fue vendida no se puede eliminar (integridad de los pedidos)
    if DetallePedido.objects.filter(semilla=semilla).first() is not None:
        error = 'No se puede eliminar ' + semilla.nombre + ' porque ya fue vendida en pedidos.'
        return render(request, 'semilla/index.html', {'semillas': Semilla.objects.all(), 'gestor': True, 'error': error})
    semilla.delete()
    return redirect('semillas')


@login_required
def crear_cliente(request):
    if not es_gestor(request):
        return redirect('semillas')
    formulario = ClienteForm(request.POST or None)
    if formulario.is_valid():
        formulario.save()
        return redirect('semillas')
    return render(request, 'cliente/crear.html', {'formulario': formulario})


def armar_carrito(request):
    carrito = request.session.get('carrito', {})
    lineas = []
    total = 0
    for id_semilla, cantidad in carrito.items():
        semilla = Semilla.objects.filter(id=int(id_semilla)).first()
        if semilla is None:
            continue  
        subtotal = semilla.precio * cantidad
        total += subtotal
        lineas.append({'semilla': semilla, 'cantidad': cantidad, 'subtotal': subtotal})
    return lineas, total


@login_required
def tienda(request):
    if obtener_cliente(request) is None:
        return redirect('inicio')
    semillas = Semilla.objects.filter(cantidad__gt=0, precio__gt=0)
    return render(request, 'tienda/tienda.html', {'semillas': semillas})


@login_required
def agregar(request, id):
    if obtener_cliente(request) is None:
        return redirect('inicio')
    semilla = Semilla.objects.get(id=id)
    formulario = CompraForm(request.POST or None)
    carrito = request.session.get('carrito', {})
    en_carrito = carrito.get(str(id), 0)
    error = ''
    if formulario.is_valid():
        cantidad = formulario.cleaned_data['cantidad']
        if semilla.precio < 1:
            error = semilla.nombre + ' aun no tiene precio asignado.'
        elif en_carrito + cantidad > semilla.cantidad:
            error = 'Cantidad no valida para ' + semilla.nombre + '. Stock disponible: ' + str(semilla.cantidad) + ' g'
        else:
            carrito[str(id)] = en_carrito + cantidad
            request.session['carrito'] = carrito
            return redirect('carrito')
    elif request.POST:
        error = 'Ingrese la cantidad en gramos como un numero entero mayor que 0.'
    else:
        return redirect('tienda')
    semillas = Semilla.objects.filter(cantidad__gt=0, precio__gt=0)
    return render(request, 'tienda/tienda.html', {'semillas': semillas, 'error': error})


@login_required
def carrito(request):
    if obtener_cliente(request) is None:
        return redirect('inicio')
    lineas, total = armar_carrito(request)
    return render(request, 'tienda/carrito.html', {'lineas': lineas, 'total': total})


@login_required
def quitar(request, id):
    if obtener_cliente(request) is None:
        return redirect('inicio')
    carrito = request.session.get('carrito', {})
    if str(id) in carrito:
        del carrito[str(id)]
    request.session['carrito'] = carrito
    return redirect('carrito')


@login_required
def confirmar(request):
    cliente = obtener_cliente(request)
    if cliente is None:
        return redirect('inicio')
    lineas, total = armar_carrito(request)
    if not lineas or request.method != 'POST':
        return redirect('carrito')
    
    for linea in lineas:
        if linea['semilla'].precio < 1:
            error = linea['semilla'].nombre + ' no tiene precio asignado.'
            return render(request, 'tienda/carrito.html', {'lineas': lineas, 'total': total, 'error': error})
        if linea['cantidad'] > linea['semilla'].cantidad:
            error = 'No hay stock suficiente de ' + linea['semilla'].nombre
            return render(request, 'tienda/carrito.html', {'lineas': lineas, 'total': total, 'error': error})
   
        pedido = Pedido.objects.create(cliente=cliente, total=total)
        for linea in lineas:
            DetallePedido.objects.create(
                pedido=pedido,
                semilla=linea['semilla'],
                cantidad=linea['cantidad'],
                subtotal=linea['subtotal'],
            )


@login_required
def pedidos(request):
    cliente = obtener_cliente(request)
    if cliente is None:
        return redirect('inicio')
    lista = []
    for pedido in Pedido.objects.filter(cliente=cliente).order_by('-id'):
        detalles = []
        for detalle in DetallePedido.objects.filter(pedido=pedido):
            detalles.append({'semilla': detalle.semilla, 'cantidad': detalle.cantidad, 'subtotal': detalle.subtotal})
        lista.append({'pedido': pedido, 'detalles': detalles})