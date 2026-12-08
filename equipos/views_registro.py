from django import forms
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import views as auth_views
from django.contrib.auth.models import Group, User
from django.db import DatabaseError
from django.shortcuts import redirect, render

from .db import mensaje_sql
from .roles import rol_de
from .views_flujo import id_solicitante


def dar_de_alta(request, usuario):
    if rol_de(usuario) != 'Solicitante':
        messages.info(request, f'Tu rol es {rol_de(usuario) or "ninguno"}: solo los Solicitantes se guardan en la tabla Solicitantes.')
        return
    try:
        id_solicitante(usuario)
    except DatabaseError as error:
        messages.error(request, f'No se pudo registrar en Solicitantes: {mensaje_sql(error)}')


class Acceso(auth_views.LoginView):
    def form_valid(self, form):
        respuesta = super().form_valid(form)
        dar_de_alta(self.request, self.request.user)
        return respuesta


class RegistroForm(UserCreationForm):
    first_name = forms.CharField(label='Nombre completo', max_length=150)
    email = forms.EmailField(label='Correo')

    class Meta:
        model = User
        fields = ('username', 'first_name', 'email')

    def clean_email(self):
        correo = self.cleaned_data['email'].strip().lower()
        if User.objects.filter(email__iexact=correo).exists():
            raise forms.ValidationError('Ese correo ya esta registrado.')
        return correo


def registro(request):
    if request.user.is_authenticated:
        return redirect('inicio')

    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            grupo, _ = Group.objects.get_or_create(name='Solicitante')
            usuario.groups.add(grupo)
            login(request, usuario)
            dar_de_alta(request, usuario)
            messages.success(request, 'Cuenta creada. Ya puedes solicitar reservas.')
            return redirect('inicio')
    else:
        form = RegistroForm()

    return render(request, 'registro.html', {'form': form})
