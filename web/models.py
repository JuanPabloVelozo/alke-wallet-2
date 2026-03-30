from django.db import models
from django.contrib.auth.models import User

# -----------------------
# PERFIL DEL USUARIO
# -----------------------
class Perfil(models.Model):
    usuario = models.OneToOneField(User, on_delete=models.CASCADE)
    saldo = models.IntegerField(default=0)  # saldo inicial

    def __str__(self):
        return self.usuario.username


# -----------------------
# CONTACTOS
# -----------------------
class Contacto(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='contactos')  # dueño del contacto
    nombre = models.CharField(max_length=100)
    email = models.EmailField(blank=True, null=True)
    telefono = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return self.nombre


# -----------------------
# TRANSACCIONES
# -----------------------
class Transaccion(models.Model):
    TIPOS = [
        ('deposito', 'Depósito'),
        ('retiro', 'Retiro'),
        ('transferencia', 'Transferencia'),
    ]

    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transacciones')
    tipo = models.CharField(max_length=20, choices=TIPOS)
    monto = models.PositiveIntegerField()
    contacto = models.ForeignKey(Contacto, on_delete=models.SET_NULL, null=True, blank=True)
    descripcion = models.CharField(max_length=255, blank=True, null=True)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.usuario.username} - {self.tipo} - {self.monto}"