from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Perfil, Contacto, Transaccion

# -----------------------
# REGISTRO DE USUARIO
# -----------------------
class RegistroForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Agregar clases Bootstrap
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})

# -----------------------
# EDICIÓN DE DATOS DEL USUARIO
# -----------------------
class UsuarioForm(forms.ModelForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})

# -----------------------
# PERFIL (saldo no editable)
# -----------------------
class PerfilForm(forms.ModelForm):
    class Meta:
        model = Perfil
        fields = []  # saldo no editable

# -----------------------
# CONTACTOS
# -----------------------
class ContactoForm(forms.ModelForm):
    class Meta:
        model = Contacto
        fields = ['nombre', 'email', 'telefono']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})

# -----------------------
# TRANSACCIONES
# -----------------------
class TransaccionForm(forms.ModelForm):
    contacto_input = forms.CharField(label='Contacto', max_length=100)

    class Meta:
        model = Transaccion
        fields = ['monto']  # tipo y descripcion se generan automáticamente

    def __init__(self, *args, **kwargs):
        self.usuario = kwargs.pop('usuario', None)
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})