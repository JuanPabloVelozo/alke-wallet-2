from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from .models import Perfil, Contacto, Transaccion
from .forms import RegistroForm, UsuarioForm, ContactoForm, TransaccionForm
import json

# login
def login_web(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos')
    return render(request, 'login.html')

@login_required
def logout_web(request):
    logout(request)
    return redirect('login')


# registro
def registro(request):
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            user = form.save()
            Perfil.objects.create(usuario=user)
            login(request, user)
            return redirect('home')
    else:
        form = RegistroForm()
    return render(request, 'registro.html', {'form': form})


# home
@login_required
def home(request):
    perfil, _ = Perfil.objects.get_or_create(usuario=request.user)
    return render(request, 'home.html', {'perfil': perfil})


# editar perfil
@login_required
def editar_perfil(request):
    if request.method == 'POST':
        form = UsuarioForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil actualizado correctamente')
            return redirect('home')
    else:
        form = UsuarioForm(instance=request.user)
    return render(request, 'editar_usuario.html', {'form': form})


# deposito y retiro 
@login_required
def saldo_operaciones(request):
    perfil = request.user.perfil
    if request.method == 'POST':
        monto = int(request.POST.get('monto', 0))
        accion = request.POST.get('accion')

        if monto <= 0:
            messages.error(request, 'El monto debe ser mayor a cero')
            return redirect('saldo_operaciones')

        # Ajustar saldo y definir descripción según tipo de operación
        if accion == 'deposito':
            perfil.saldo += monto
            descripcion = 'Depósito de entrada'
        elif accion == 'retiro':
            if perfil.saldo < monto:
                messages.error(request, 'Saldo insuficiente')
                return redirect('saldo_operaciones')
            perfil.saldo -= monto
            descripcion = 'Retiro de salida'
        else:
            messages.error(request, 'Acción no válida')
            return redirect('saldo_operaciones')

        perfil.save()

        # Crear transacción con la descripción correcta
        Transaccion.objects.create(
            usuario=request.user,
            tipo=accion,
            monto=monto,
            descripcion=descripcion
        )

        messages.success(request, f'{descripcion} de ${monto} realizado')
        return redirect('saldo_operaciones')

    historial = Transaccion.objects.filter(
        usuario=request.user, tipo__in=['deposito', 'retiro']
    ).order_by('-fecha')

    return render(request, 'saldo_operaciones.html', {'perfil': perfil, 'historial': historial})


# transferencias
@login_required
def crear_transferencia(request):
    contactos = Contacto.objects.filter(usuario=request.user).order_by('nombre')

    if request.method == 'POST':
        contacto_id = request.POST.get('contacto_id')
        monto = request.POST.get('monto')
        descripcion = request.POST.get('descripcion', '')

        perfil_emisor = request.user.perfil

        # Validaciones
        if not contacto_id:
            messages.error(request, 'Debe seleccionar un contacto')
            return redirect('crear_transferencia')
        if not monto or int(monto) <= 0:
            messages.error(request, 'Ingrese un monto válido')
            return redirect('crear_transferencia')

        contacto = get_object_or_404(Contacto, id=contacto_id, usuario=request.user)
        monto = int(monto)

        if perfil_emisor.saldo < monto:
            messages.error(request, 'Saldo insuficiente')
            return redirect('crear_transferencia')

        # Reducir saldo del emisor
        perfil_emisor.saldo -= monto
        perfil_emisor.save()

        # Registrar la transferencia
        transaccion = Transaccion.objects.create(
            usuario=request.user,
            tipo='transferencia',
            monto=monto,
            contacto=contacto,
            descripcion=descripcion or f'Transferencia a {contacto.nombre}'
        )

        messages.success(request, f'Transferencia de ${monto} enviada a {contacto.nombre}')
        return redirect('listar_transacciones')

    # Historial de transferencias
    historial = Transaccion.objects.filter(usuario=request.user, tipo='transferencia').order_by('-fecha')
    return render(request, 'crear_transferencia.html', {'contactos': contactos, 'historial': historial})


# lista transacciones
@login_required
def listar_transacciones(request):
    transacciones = Transaccion.objects.filter(usuario=request.user).order_by('-fecha')
    
    # Filtro por tipo
    tipo = request.GET.get('tipo')
    if tipo:
        transacciones = transacciones.filter(tipo=tipo)
    
    return render(request, 'transacciones.html', {'transacciones': transacciones, 'tipo_seleccionado': tipo})

# contactos CRUD
@login_required
def listar_contactos(request):
    contactos = Contacto.objects.filter(usuario=request.user)
    return render(request, 'contactos.html', {'contactos': contactos})

@login_required
def crear_contacto(request):
    if request.method == 'POST':
        form = ContactoForm(request.POST)
        if form.is_valid():
            contacto = form.save(commit=False)
            contacto.usuario = request.user
            contacto.save()
            return redirect('listar_contactos')
    else:
        form = ContactoForm()
    return render(request, 'crear_contacto.html', {'form': form})

@login_required
def editar_contacto(request, contacto_id):
    contacto = get_object_or_404(Contacto, id=contacto_id, usuario=request.user)
    if request.method == 'POST':
        form = ContactoForm(request.POST, instance=contacto)
        if form.is_valid():
            form.save()
            return redirect('listar_contactos')
    else:
        form = ContactoForm(instance=contacto)
    return render(request, 'editar_contacto.html', {'form': form})

@login_required
def eliminar_contacto(request, contacto_id):
    contacto = get_object_or_404(Contacto, id=contacto_id, usuario=request.user)
    contacto.delete()
    return redirect('listar_contactos')


# error 403
def error_403(request, exception=None):
    return render(request, 'error403.html', status=403)