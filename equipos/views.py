from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import IntegrityError
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from .db import consultar, ejecutar, llamar
from .roles import rol_de, rol_requerido

ESTADOS = ('Disponible', 'Prestado', 'En revision', 'Baja')


@login_required
def inicio(request):
    rol = rol_de(request.user)
    contexto = {'rol': rol}

    if rol in ('Administrador', 'Encargado'):
        estados = {f['Estado']: f['Total'] for f in consultar("SELECT Estado, COUNT(*) AS Total FROM Equipos GROUP BY Estado")}
        contexto['equipos_estado'] = [(e, estados.get(e, 0)) for e in ESTADOS]
        contexto['total_equipos'] = sum(estados.values())

        reservas = {f['Estado']: f['Total'] for f in consultar("SELECT Estado, COUNT(*) AS Total FROM Reservas GROUP BY Estado")}
        contexto['reservas_estado'] = [
            (e, reservas.get(e, 0))
            for e in ('Solicitada', 'Confirmada', 'Cancelada', 'Finalizada')]

        contexto['prestamos_activos'] = consultar("SELECT COUNT(*) AS Total FROM Prestamos WHERE Devolucion IS NULL")[0]['Total']

        contexto['proximas'] = consultar("""SELECT TOP 5 r.Folio, s.Nombre AS Solicitante, r.Inicio, r.Fin, r.Estado,
                   COUNT(d.IdDetalle) AS Equipos
            FROM Reservas r
            INNER JOIN Solicitantes s ON s.IdSolicitante = r.IdSolicitante
            LEFT JOIN DetalleReservas d ON d.IdReserva = r.IdReserva
            WHERE r.Fin >= SYSDATETIME() AND r.Estado IN ('Solicitada', 'Confirmada')
            GROUP BY r.Folio, s.Nombre, r.Inicio, r.Fin, r.Estado
            ORDER BY r.Inicio""")

    if rol == 'Administrador':
        contexto['total_categorias'] = consultar(
            "SELECT COUNT(*) AS Total FROM Categorias")[0]['Total']
        contexto['total_solicitantes'] = consultar(
            "SELECT COUNT(*) AS Total FROM Solicitantes")[0]['Total']

    return render(request, 'inicio.html', contexto)



@rol_requerido('Administrador')
def equipos_lista(request):
    equipos = consultar("""SELECT e.IdEquipo, e.Inventario, c.Nombre AS Categoria, e.Estado, e.Stock,
               (SELECT COALESCE(SUM(d.Cantidad), 0) FROM DetalleReservas d
                INNER JOIN Prestamos p ON p.IdDetalle = d.IdDetalle
                WHERE d.IdEquipo = e.IdEquipo AND p.Devolucion IS NULL) AS EnPrestamo
        FROM Equipos e
        INNER JOIN Categorias c ON c.IdCategoria = e.IdCategoria
        ORDER BY c.Nombre, e.Inventario""")
    for e in equipos:
        e['Libres'] = max(0, e['Stock'] - e['EnPrestamo'])
    return render(request, 'equipos_lista.html',
                  {'rol': rol_de(request.user), 'equipos': equipos})


@rol_requerido('Administrador')
def equipo_nuevo(request):
    categorias_db = consultar("SELECT IdCategoria, Nombre FROM Categorias ORDER BY Nombre")
    ids_validos = [c['IdCategoria'] for c in categorias_db]

    if request.method == 'POST':
        inventario = request.POST.get('inventario', '').strip().upper()
        id_categoria = request.POST.get('categoria', '')
        estado = request.POST.get('estado', 'Disponible')
        stock_txt = request.POST.get('stock', '1').strip()
        error = None

        # VALIDACION EN EL SERVIDOR
        if not inventario or len(inventario) > 30:
            error = 'El inventario es obligatorio y mide maximo 30 caracteres.'
        elif not id_categoria.isdigit() or int(id_categoria) not in ids_validos:
            error = 'Selecciona una categoria valida.'
        elif estado not in ('Disponible', 'Baja'):
            error = 'El estado inicial solo puede ser Disponible o Baja.'
        elif not stock_txt.isdigit() or int(stock_txt) > 100000:
            error = 'El stock debe ser un numero entero de 0 en adelante.'

        if not error:
            try:
                ejecutar("INSERT INTO Equipos (IdCategoria, Inventario, Estado, Stock) VALUES (%s, %s, %s, %s)",
                    [int(id_categoria), inventario, estado, int(stock_txt)])
                messages.success(request, f'Equipo {inventario} registrado.')
                return redirect('equipos_lista')
            except IntegrityError:
                error = 'Ya existe un equipo con ese numero de inventario.'
        messages.error(request, error)

    return render(request, 'equipo_form.html',
                  {'rol': rol_de(request.user), 'categorias': categorias_db})


@rol_requerido('Administrador')
@require_POST
def equipo_estado(request, id_equipo):
    nuevo = request.POST.get('estado', '')
    if nuevo not in ('Disponible', 'Baja'):
        messages.error(request, 'Estado no permitido.')
        return redirect('equipos_lista')

    filas = ejecutar("UPDATE Equipos SET Estado = %s WHERE IdEquipo = %s AND Estado IN ('Disponible', 'Baja')",
        [nuevo, id_equipo])
    if filas:
        messages.success(request, 'Estado actualizado.')
    else:
        messages.error(request, 'No se puede cambiar el estado de un equipo prestado o en revision.')
    return redirect('equipos_lista')


@rol_requerido('Administrador')
@require_POST
def equipo_stock(request, id_equipo):
    texto = request.POST.get('stock', '').strip()
    if not texto.isdigit() or int(texto) > 100000:
        messages.error(request, 'El stock debe ser un numero entero de 0 en adelante.')
    else:
        ejecutar("UPDATE Equipos SET Stock = %s WHERE IdEquipo = %s", [int(texto), id_equipo])
        messages.success(request, 'Stock actualizado.')
    return redirect('equipos_lista')



@rol_requerido('Administrador')
def categorias(request):
    if request.method == 'POST':
        nombre = request.POST.get('nombre', '').strip()
        if not nombre or len(nombre) > 80:
            messages.error(request, 'El nombre es obligatorio y mide maximo 80 caracteres.')
        else:
            try:
                ejecutar("INSERT INTO Categorias (Nombre) VALUES (%s)", [nombre])
                messages.success(request, f'Categoria {nombre} registrada.')
            except IntegrityError:
                messages.error(request, 'Esa categoria ya existe.')
        return redirect('categorias')

    lista = consultar("""SELECT c.IdCategoria, c.Nombre, COUNT(e.IdEquipo) AS Equipos
        FROM Categorias c
        LEFT JOIN Equipos e ON e.IdCategoria = c.IdCategoria
        GROUP BY c.IdCategoria, c.Nombre
        ORDER BY c.Nombre""")
    return render(request, 'categorias.html',
                  {'rol': rol_de(request.user), 'categorias': lista})



@rol_requerido('Administrador')
def reportes(request):
    ranking = llamar("EXEC RankingCategorias")
    pivot = consultar("""SELECT Categoria, [1] AS Enero, [2] AS Febrero, [3] AS Marzo, [4] AS Abril,
               [5] AS Mayo, [6] AS Junio, [7] AS Julio, [8] AS Agosto,
               [9] AS Septiembre, [10] AS Octubre, [11] AS Noviembre, [12] AS Diciembre
        FROM (
            SELECT Categorias.Nombre AS Categoria, MONTH(Prestamos.Entrega) AS Mes, Prestamos.IdPrestamo
            FROM Prestamos
            INNER JOIN DetalleReservas ON Prestamos.IdDetalle = DetalleReservas.IdDetalle
            INNER JOIN Equipos ON DetalleReservas.IdEquipo = Equipos.IdEquipo
            INNER JOIN Categorias ON Equipos.IdCategoria = Categorias.IdCategoria
        ) AS Fuente
        PIVOT (
            COUNT(IdPrestamo)
            FOR Mes IN ([1],[2],[3],[4],[5],[6],[7],[8],[9],[10],[11],[12])
        ) AS PivotPrestamos
        ORDER BY Categoria""")
    meses = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio',
             'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre']
    filas = [{'categoria': f['Categoria'], 'valores': [f[m] for m in meses]} for f in pivot]
    return render(request, 'reportes.html', {'rol': rol_de(request.user), 'ranking': ranking, 'meses': meses, 'pivot': filas})

