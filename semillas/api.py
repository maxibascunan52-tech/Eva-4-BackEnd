from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import api_view
from .models import Semilla, Cliente, Pedido, DetallePedido
from .serializers import (SemillaSerializer, ClienteSerializer, PedidoSerializer,
                          CompraSerializer)
from .views import obtener_cliente, es_gestor

# Todas las vistas exigen token (REST_FRAMEWORK en settings.py), excepto /api/login/


def sin_permiso(mensaje):
    return Response({'detalle': mensaje}, status=status.HTTP_403_FORBIDDEN)


# ---------- Autenticacion ----------

@api_view(['POST'])
def logout_api(request):
    # cerrar sesion = eliminar el token del usuario
    request.user.auth_token.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)


# ---------- Semillas (CRUD, incluye imagen) ----------

@api_view(['GET', 'POST'])
def semilla_list(request):
    if request.method == 'GET':
        semillas = Semilla.objects.all()
        serializer = SemillaSerializer(semillas, many=True, context={'request': request})
        return Response(serializer.data)

    if request.method == 'POST':
        if not es_gestor(request):
            return sin_permiso('Solo el administrador puede crear semillas.')
        serializer = SemillaSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def semilla_detail(request, pk):
    try:
        semilla = Semilla.objects.get(pk=pk)
    except Semilla.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        serializer = SemillaSerializer(semilla, context={'request': request})
        return Response(serializer.data)

    if not es_gestor(request):
        return sin_permiso('Solo el administrador puede modificar semillas.')

    if request.method == 'PUT':
        serializer = SemillaSerializer(semilla, data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'PATCH':
        serializer = SemillaSerializer(semilla, data=request.data, partial=True, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'DELETE':
        # una semilla vendida no se puede eliminar (integridad de los pedidos)
        if DetallePedido.objects.filter(semilla=semilla).first() is not None:
            return Response({'detalle': 'No se puede eliminar una semilla que ya fue vendida.'},
                            status=status.HTTP_409_CONFLICT)
        semilla.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# ---------- Clientes (solo administrador) ----------

@api_view(['GET', 'POST'])
def cliente_list(request):
    if not es_gestor(request):
        return sin_permiso('Solo el administrador puede gestionar clientes.')

    if request.method == 'GET':
        clientes = Cliente.objects.all()
        serializer = ClienteSerializer(clientes, many=True)
        return Response(serializer.data)

    if request.method == 'POST':
        serializer = ClienteSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ---------- Proceso de compra (solo clientes) ----------

@api_view(['GET'])
def tienda(request):
    # semillas disponibles para comprar: con stock y con precio
    if obtener_cliente(request) is None:
        return sin_permiso('Solo los clientes pueden acceder a la tienda.')
    semillas = Semilla.objects.filter(cantidad__gt=0, precio__gt=0)
    serializer = SemillaSerializer(semillas, many=True, context={'request': request})
    return Response(serializer.data)


@api_view(['GET', 'POST'])
def pedido_list(request):
    cliente = obtener_cliente(request)
    if cliente is None:
        return sin_permiso('Solo los clientes pueden comprar o ver sus pedidos.')

    if request.method == 'GET':
        pedidos = Pedido.objects.filter(cliente=cliente).order_by('-id')
        serializer = PedidoSerializer(pedidos, many=True)
        return Response(serializer.data)

    if request.method == 'POST':
        # el cliente envia en el cuerpo las semillas y los gramos que desea comprar
        compra = CompraSerializer(data=request.data)
        if not compra.is_valid():
            return Response(compra.errors, status=status.HTTP_400_BAD_REQUEST)

        # juntar los gramos si una semilla viene repetida
        gramos = {}
        semillas = {}
        for item in compra.validated_data['items']:
            semilla = item['semilla']
            semillas[semilla.id] = semilla
            gramos[semilla.id] = gramos.get(semilla.id, 0) + item['cantidad']

        # validar precio y stock de todas las semillas antes de registrar nada
        total = 0
        subtotales = {}
        for id_semilla, cantidad in gramos.items():
            semilla = semillas[id_semilla]
            if semilla.precio < 1:
                return Response({'detalle': semilla.nombre + ' no tiene precio asignado.'},
                                status=status.HTTP_400_BAD_REQUEST)
            if cantidad > semilla.cantidad:
                return Response({'detalle': 'Stock insuficiente de ' + semilla.nombre +
                                 '. Disponible: ' + str(semilla.cantidad) + ' g'},
                                status=status.HTTP_400_BAD_REQUEST)
            subtotales[id_semilla] = semilla.precio * cantidad
            total += subtotales[id_semilla]

        # registrar el pedido, su detalle y descontar el stock
        pedido = Pedido.objects.create(cliente=cliente, total=total)
        for id_semilla, cantidad in gramos.items():
            semilla = semillas[id_semilla]
            DetallePedido.objects.create(
                pedido=pedido,
                semilla=semilla,
                cantidad=cantidad,
                subtotal=subtotales[id_semilla],
            )
            semilla.cantidad = semilla.cantidad - cantidad
            semilla.save()
        serializer = PedidoSerializer(pedido)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def pedido_detail(request, pk):
    cliente = obtener_cliente(request)
    if cliente is None:
        return sin_permiso('Solo los clientes pueden ver sus pedidos.')
    try:
        # solo se puede consultar un pedido propio
        pedido = Pedido.objects.get(pk=pk, cliente=cliente)
    except Pedido.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)
    serializer = PedidoSerializer(pedido)
    return Response(serializer.data)