from django.contrib import messages
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .db import consultar, ejecutar
from .roles import rol_de, rol_requerido


@rol_requerido('Encargado', 'Administrador')
def revision_lista(request):
    equipos = consultar("""SELECT e.IdEquipo, e.Inventario, c.Nombre AS Categoria,
            (SELECT MAX(p.Devolucion)
             FROM Prestamos p
             INNER JOIN DetalleReservas d ON d.IdDetalle = p.IdDetalle
             WHERE d.IdEquipo = e.IdEquipo) AS UltimaDevolucion
        FROM Equipos e
        INNER JOIN Categorias c ON c.IdCategoria = e.IdCategoria
        WHERE e.Estado = 'En revision'
        ORDER BY e.Inventario""")
    return render(request, 'revision_lista.html',
                  {'rol': rol_de(request.user), 'equipos': equipos})


@rol_requerido('Encargado', 'Administrador')
@require_POST
def revision_resolver(request, id_equipo):
    nuevo = request.POST.get('estado', '')
    if nuevo not in ('Disponible', 'Baja'):
        messages.error(request, 'Estado no permitido.')
    else:
        filas = ejecutar(
            "UPDATE Equipos SET Estado = %s WHERE IdEquipo = %s AND Estado = 'En revision'",
            [nuevo, id_equipo])
        if filas:
            messages.success(request, 'Revision registrada: el equipo quedo ' + nuevo + '.')
        else:
            messages.error(request, 'Ese equipo ya no esta en revision.')
    return redirect('revision_lista')
