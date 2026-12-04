from rest_framework import serializers
from semillas.models import Semilla, Cliente, Pedido, DetallePedido


class SemillaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Semilla
        fields = '__all__'

    def validate_nombre(self, nombre):
        if len(nombre.strip()) < 3:
            raise serializers.ValidationError('El nombre debe tener al menos 3 caracteres.')
        return nombre

    def validate_cantidad(self, cantidad):
        if cantidad < 0:
            raise serializers.ValidationError('El stock no puede ser negativo.')
        return cantidad

    def validate_precio(self, precio):
        if precio < 1:
            raise serializers.ValidationError('El precio por gramo debe ser mayor que 0.')
        return precio

    def validate_imagen(self, imagen):
        # limite de 2 MB para las imagenes
        if imagen is not None and imagen.size > 2 * 1024 * 1024:
            raise serializers.ValidationError('La imagen no puede superar los 2 MB.')
        return imagen


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = '__all__'

    def validate_usuario(self, usuario):
        if Cliente.objects.filter(usuario=usuario).first() is not None:
            raise serializers.ValidationError('Ya existe un cliente con ese usuario.')
        return usuario

    def validate_correo(self, correo):
        if '@' not in correo:
            raise serializers.ValidationError('Ingrese un correo valido.')
        return correo


class DetallePedidoSerializer(serializers.ModelSerializer):
    semilla_nombre = serializers.CharField(source='semilla.nombre', read_only=True)

    class Meta:
        model = DetallePedido
        fields = ['id', 'semilla', 'semilla_nombre', 'cantidad', 'subtotal']


class PedidoSerializer(serializers.ModelSerializer):
    detalles = DetallePedidoSerializer(many=True, read_only=True)

    class Meta:
        model = Pedido
        fields = ['id', 'cliente', 'total', 'detalles']


class ItemCompraSerializer(serializers.Serializer):
    semilla = serializers.PrimaryKeyRelatedField(queryset=Semilla.objects.all())
    cantidad = serializers.IntegerField(min_value=1)


class CompraSerializer(serializers.Serializer):
    items = ItemCompraSerializer(many=True, allow_empty=False)