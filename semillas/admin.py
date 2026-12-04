from django.contrib import admin
from .models import Semilla, Cliente, Pedido, DetallePedido

admin.site.register(Semilla)
admin.site.register(Cliente)
admin.site.register(Pedido)
admin.site.register(DetallePedido)
# Register your models here.