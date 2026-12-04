from django.db import models

class Semilla(models.Model):
    imagen = models.ImageField(upload_to='imagenes/', verbose_name="Imagen", null=True, blank=True)
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    fecha_cosecha = models.DateField()
    cantidad = models.IntegerField(verbose_name="Stock (gramos)")
    precio = models.IntegerField(default=0, verbose_name="Precio por gramo ($)")

    def __str__(self):
        fila = ('Semilla: ' + self.nombre + ' - ' + 'Descripcion: ' + self.descripcion +
                ' - ' + 'Fecha de cosecha: ' + str(self.fecha_cosecha) +
                ' - ' + 'Stock: ' + str(self.cantidad) + ' g' +
                ' - ' + 'Precio: ' + str(self.precio) + ' por gramo')
        return fila

    def stock_kg(self):
        # el stock se guarda en gramos; aqui se muestra en kilogramos
        return self.cantidad / 1000

    def delete(self, using=None, keep_parents=False):
        if self.imagen:
            self.imagen.storage.delete(self.imagen.name)
        super().delete()


class Cliente(models.Model):
    # 'usuario' es el nombre de usuario con el que el cliente inicia sesion
    usuario = models.CharField(max_length=150)
    nombre = models.CharField(max_length=100)
    correo = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre + ' (' + self.usuario + ')'


class Pedido(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    total = models.IntegerField(default=0)

    def __str__(self):
        return 'Pedido ' + str(self.id) + ' - ' + self.cliente.nombre


class DetallePedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='detalles')
    semilla = models.ForeignKey(Semilla, on_delete=models.PROTECT)
    cantidad = models.IntegerField(verbose_name="Cantidad (gramos)")
    subtotal = models.IntegerField()

    def __str__(self):
        return self.semilla.nombre + ' x ' + str(self.cantidad) + ' g'