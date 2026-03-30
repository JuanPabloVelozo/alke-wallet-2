from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_web, name='login'),
    path('logout/', views.logout_web, name='logout'),
    path('registro/', views.registro, name='registro'),
    path('perfil/', views.editar_perfil, name='editar_perfil'),

    path('saldo/', views.saldo_operaciones, name='saldo_operaciones'),
    path('transferencia/', views.crear_transferencia, name='crear_transferencia'),
    path('transacciones/', views.listar_transacciones, name='listar_transacciones'),

    path('contactos/', views.listar_contactos, name='listar_contactos'),
    path('contactos/crear/', views.crear_contacto, name='crear_contacto'),
    path('contactos/editar/<int:contacto_id>/', views.editar_contacto, name='editar_contacto'),
    path('contactos/eliminar/<int:contacto_id>/', views.eliminar_contacto, name='eliminar_contacto'),
]