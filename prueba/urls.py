"""
URL configuration for prueba project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from semillas import views
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.inicio, name='inicio'),
    path("nosotros/", views.nosotros, name="nosotros"),
    path("semillas/", views.semillas, name="semillas"),
    path("semillas/crear/", views.crear, name="crear"),
    path("semillas/editar/<int:id>/", views.editar, name="editar"),
    path("semillas/eliminar/<int:id>/", views.eliminar, name="eliminar"),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('clientes/crear/', views.crear_cliente, name='crear_cliente'),
    path('tienda/', views.tienda, name='tienda'),
    path('tienda/agregar/<int:id>/', views.agregar, name='agregar'),
    path('carrito/', views.carrito, name='carrito'),
    path('carrito/quitar/<int:id>/', views.quitar, name='quitar'),
    path('carrito/confirmar/', views.confirmar, name='confirmar'),
    path('pedidos/', views.pedidos, name='pedidos'),
    path('pedidos/', views.pedidos, name='pedidos'),
    path('api/', include('semillas.api_urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)