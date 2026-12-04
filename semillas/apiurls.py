from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token
from . import api

urlpatterns = [
    path('login/', obtain_auth_token),
    path('logout/', api.logout_api),
    path('semillas/', api.semilla_list),
    path('semillas/<int:pk>/', api.semilla_detail),
    path('clientes/', api.cliente_list),
    path('tienda/', api.tienda),
    path('pedidos/', api.pedido_list),
    path('pedidos/<int:pk>/', api.pedido_detail),
]