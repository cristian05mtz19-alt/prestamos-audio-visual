

from datetime import datetime

from django.contrib import messages
from django.db import DatabaseError, IntegrityError
from django.http import Http404
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .db import consultar, ejecutar, llamar, mensaje_sql
from .roles import rol_de, rol_requerido

ESTADOS_RESERVA = ('Solicitada', 'Confirmada', 'Cancelada', 'Finalizada')
MAX_EQUIPOS = 5


def id_solicitante(usuario):
    fila = consultar("SELECT IdSolicitante FROM Solicitantes WHERE UsuarioDjango = %s", [usuario.id])
    if fila:
        return fila[0]['IdSolicitante']

    nombre = (usuario.get_full_name() or usuario.username)[:100]
    correo = (usuario.email or f'{usuario.username}@escuela.mx')[:150]
    try:
        ejecutar("INSERT INTO Solicitantes (Nombre, Correo, UsuarioDjango) VALUES (%s, %s, %s)",
                 [nombre, correo, usuario.id])
    except IntegrityError:
        correo = f'{usuario.username}.{usuario.id}@escuela.mx'[:150]
        ejecutar("INSERT INTO Solicitantes (Nombre, Correo, UsuarioDjango) VALUES (%s, %s, %s)",
                 [nombre, correo, usuario.id])
    return consultar("SELECT IdSolicitante FROM Solicitantes WHERE UsuarioDjango = %s",
                     [usuario.id])[0]['IdSolicitante']


def llamar_y_avisar(request, sql, params, texto_exito=None):
    try:
        filas = llamar(sql, params)
    except DatabaseError as error:
        messages.error(request, mensaje_sql(error))
        return None

    if not filas:
        messages.error(request, 'La base de datos no devolvio respuesta.')
        return None

    fila = filas[0]
    if fila['Exito'] == 1:
        messages.success(request, texto_exito or fila['Mensaje'])
        return fila
    messages.error(request, fila['Mensaje'])
    return None

@rol_requerido('Solicitante')
def reserva_nueva(request):
    equipos = consultar("""SELECT e.IdEquipo, e.Inventario, c.Nombre AS Categoria, e.Estado, e.Stock,
               (SELECT COALESCE(SUM(d.Cantidad), 0) FROM DetalleReservas d
                INNER JOIN Prestamos p ON p.IdDetalle = d.IdDetalle
                WHERE d.IdEquipo = e.IdEquipo AND p.Devolucion IS NULL) AS EnPrestamo
        FROM Equipos e
        INNER JOIN Categorias c ON c.IdCategoria = e.IdCategoria
        WHERE e.Estado <> 'Baja'
        ORDER BY c.Nombre, e.Inventario """)
    for e in equipos:
        e['Libres'] = max(0, e['Stock'] - e['EnPrestamo'])
    libres = {e['IdEquipo'] for e in equipos if e['Estado'] == 'Disponible' and e['Libres'] > 0}
    stock = {e['IdEquipo']: e['Libres'] for e in equipos}
    cantidades = {}
    datos = {'inicio': '', 'fin': '', 'elegidos': []}

    if request.method == 'POST':
        inicio_txt = request.POST.get('inicio', '')
        fin_txt = request.POST.get('fin', '')
        elegidos = request.POST.getlist('equipos')
        datos = {'inicio': inicio_txt, 'fin': fin_txt, 'elegidos': elegidos}
        ids = [int(i) for i in elegidos if i.isdigit()]
        for i in ids:
            texto = request.POST.get(f'cantidad_{i}', '1').strip()
            cantidades[i] = int(texto) if texto.isdigit() else 0

        try:
            inicio = datetime.strptime(inicio_txt, '%Y-%m-%dT%H:%M')
            fin = datetime.strptime(fin_txt, '%Y-%m-%dT%H:%M')
        except ValueError:
            messages.error(request, 'Escribe fechas y horas validas.')
        else:
            if inicio < datetime.now().replace(second=0, microsecond=0):
                messages.error(request, 'No puedes reservar en una fecha u hora que ya paso.')
            elif fin <= inicio:
                messages.error(request, 'El fin de la reserva debe ser posterior al inicio.')
            elif not ids:
                messages.error(request, 'Elige al menos un equipo.')
            elif len(ids) > MAX_EQUIPOS:
                messages.error(request, f'Puedes reservar maximo {MAX_EQUIPOS} equipos por solicitud.')
            elif any(i not in libres for i in ids):
                messages.error(request, 'Elige solo equipos que esten disponibles.')
            elif any(not 1 <= cantidades[i] <= stock[i] for i in ids):
                messages.error(request, 'La cantidad de cada equipo debe ser de 1 hasta sus unidades disponibles.')
            else:
                parametros = ([id_solicitante(request.user), inicio, fin, request.user.username]
                              + ids + [None] * (MAX_EQUIPOS - len(ids))
                              + [cantidades[i] for i in ids] + [1] * (MAX_EQUIPOS - len(ids)))
                fila = llamar_y_avisar(request,
                                       "EXEC SolicitarReserva %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s",
                                       parametros)
                if fila:
                    return redirect('mis_reservas')

    for e in equipos:
        e['Cantidad'] = cantidades.get(e['IdEquipo'], 1)

    return render(request, 'reserva_nueva.html',
                  {'rol': rol_de(request.user), 'equipos': equipos, 'maximo': MAX_EQUIPOS, **datos})


@rol_requerido('Solicitante')
def mis_reservas(request):
    solicitante = id_solicitante(request.user)

    reservas = consultar("""SELECT r.IdReserva, r.Folio, r.Inicio, r.Fin, r.Estado,
            (SELECT STRING_AGG(e.Inventario + ' x' + CAST(d.Cantidad AS VARCHAR(10)), ', ')
             FROM DetalleReservas d
             INNER JOIN Equipos e ON e.IdEquipo = d.IdEquipo
             WHERE d.IdReserva = r.IdReserva) AS Equipos
        FROM Reservas r
        WHERE r.IdSolicitante = %s
        ORDER BY r.Inicio DESC""", [solicitante])

    movimientos = consultar("""SELECT r.Folio, e.Inventario, p.Entrega, p.Devolucion
        FROM Prestamos p
        INNER JOIN DetalleReservas d ON d.IdDetalle = p.IdDetalle
        INNER JOIN Reservas r ON r.IdReserva = d.IdReserva
        INNER JOIN Equipos e ON e.IdEquipo = d.IdEquipo
        WHERE r.IdSolicitante = %s
        ORDER BY p.Entrega DESC""", [solicitante])

    return render(request, 'mis_reservas.html',
                  {'rol': rol_de(request.user), 'reservas': reservas, 'movimientos': movimientos})


@rol_requerido('Encargado')
def reservas_lista(request):
    estado = request.GET.get('estado', '')
    if estado not in ESTADOS_RESERVA:
        estado = ''

    reservas = consultar("""SELECT r.IdReserva, r.Folio, s.Nombre AS Solicitante, r.Inicio, r.Fin, r.Estado,
            (SELECT COUNT(*) FROM DetalleReservas d WHERE d.IdReserva = r.IdReserva) AS Equipos
        FROM Reservas r
        INNER JOIN Solicitantes s ON s.IdSolicitante = r.IdSolicitante
        WHERE (%s = '' OR r.Estado = %s)
        ORDER BY CASE r.Estado WHEN 'Solicitada' THEN 0 WHEN 'Confirmada' THEN 1 ELSE 2 END,
                 r.Inicio DESC""", [estado, estado])

    return render(request, 'reservas_lista.html',
                  {'rol': rol_de(request.user), 'reservas': reservas,
                   'estado': estado, 'estados': ESTADOS_RESERVA})


@rol_requerido('Encargado')
def reserva_detalle(request, id_reserva):
    reserva = consultar("""SELECT r.IdReserva, r.Folio, s.Nombre AS Solicitante, s.Correo, r.Inicio, r.Fin, r.Estado
        FROM Reservas r
        INNER JOIN Solicitantes s ON s.IdSolicitante = r.IdSolicitante
        WHERE r.IdReserva = %s""", [id_reserva])
    if not reserva:
        raise Http404('La reserva no existe.')

    equipos = consultar("""SELECT d.IdDetalle, e.Inventario, c.Nombre AS Categoria, e.Estado AS EstadoEquipo,
               d.Cantidad, p.IdPrestamo, p.Entrega, p.Devolucion
        FROM DetalleReservas d
        INNER JOIN Equipos e ON e.IdEquipo = d.IdEquipo
        INNER JOIN Categorias c ON c.IdCategoria = e.IdCategoria
        LEFT JOIN Prestamos p ON p.IdDetalle = d.IdDetalle
        WHERE d.IdReserva = %s
        ORDER BY e.Inventario""", [id_reserva])

    return render(request, 'reserva_detalle.html',
                  {'rol': rol_de(request.user), 'reserva': reserva[0], 'equipos': equipos})


@rol_requerido('Encargado')
@require_POST
def reserva_confirmar(request, id_reserva):
    llamar_y_avisar(request, "EXEC ConfirmarReserva %s, %s",
                    [id_reserva, request.user.username])
    return redirect('reserva_detalle', id_reserva=id_reserva)


@rol_requerido('Encargado')
@require_POST
def equipo_entregar(request, id_reserva, id_detalle):
    datos = consultar("""SELECT d.Cantidad, e.Stock,
               (SELECT COALESCE(SUM(d2.Cantidad), 0) FROM DetalleReservas d2
                INNER JOIN Prestamos p ON p.IdDetalle = d2.IdDetalle
                WHERE d2.IdEquipo = d.IdEquipo AND p.Devolucion IS NULL) AS EnPrestamo
        FROM DetalleReservas d
        INNER JOIN Equipos e ON e.IdEquipo = d.IdEquipo
        WHERE d.IdDetalle = %s""", [id_detalle])
    if datos and datos[0]['Stock'] - datos[0]['EnPrestamo'] < datos[0]['Cantidad']:
        messages.error(request, 'No hay unidades disponibles de este equipo hasta que se devuelvan.')
        return redirect('reserva_detalle', id_reserva=id_reserva)
    llamar_y_avisar(request, "EXEC EntregarEquipo %s, %s",
                    [id_detalle, request.user.username])
    return redirect('reserva_detalle', id_reserva=id_reserva)


@rol_requerido('Encargado')
@require_POST
def equipo_devolver(request, id_reserva, id_prestamo):
    descripcion = request.POST.get('descripcion', '').strip()[:500] or None
    if descripcion:
        texto = 'Devolucion registrada con incidencia: el equipo quedo En revision.'
    else:
        texto = 'Devolucion registrada.'
    llamar_y_avisar(request, "EXEC RegistrarDevolucion %s, %s, %s",
                    [id_prestamo, request.user.username, descripcion], texto)
    return redirect('reserva_detalle', id_reserva=id_reserva)



def cancelar(request, id_reserva, id_solicitante_dueno=None):
    sql = """UPDATE Reservas SET Estado = 'Cancelada'
             WHERE IdReserva = %s AND Estado IN ('Solicitada', 'Confirmada')
             AND NOT EXISTS (SELECT 1 FROM DetalleReservas d
                             INNER JOIN Prestamos p ON p.IdDetalle = d.IdDetalle
                             WHERE d.IdReserva = Reservas.IdReserva)"""
    params = [id_reserva]
    if id_solicitante_dueno is not None:
        sql += " AND IdSolicitante = %s"
        params.append(id_solicitante_dueno)
    if ejecutar(sql, params):
        messages.success(request, 'Reserva cancelada.')
    else:
        messages.error(request, 'No se puede cancelar: la reserva ya tiene equipos entregados o ya no esta activa.')


@rol_requerido('Encargado')
@require_POST
def reserva_cancelar(request, id_reserva):
    cancelar(request, id_reserva)
    return redirect('reserva_detalle', id_reserva=id_reserva)


@rol_requerido('Solicitante')
@require_POST
def reserva_cancelar_propia(request, id_reserva):
    cancelar(request, id_reserva, id_solicitante(request.user))
    return redirect('mis_reservas')
