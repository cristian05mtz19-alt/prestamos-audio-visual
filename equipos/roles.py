from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.http import HttpResponseForbidden

ROLES = ('Administrador', 'Encargado', 'Solicitante')


def rol_de(usuario):
    if not usuario.is_authenticated:
        return None
    if usuario.is_superuser:
        return 'Administrador'
    nombres = set(usuario.groups.values_list('name', flat=True))
    for rol in ROLES:
        if rol in nombres:
            return rol
    return None


def rol_requerido(*roles_permitidos):
    def decorador(vista):
        @wraps(vista)
        def interna(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if rol_de(request.user) not in roles_permitidos:
                return HttpResponseForbidden('Acceso denegado: tu rol no tiene permiso para esta operacion.')
            return vista(request, *args, **kwargs)
        return interna
    return decorador
