import re

from django.db import connection


def consultar(sql, params=None):
    
    with connection.cursor() as cursor:
        cursor.execute(sql, params or [])
        columnas = [c[0] for c in cursor.description]
        return [dict(zip(columnas, fila)) for fila in cursor.fetchall()]


def ejecutar(sql, params=None):

    with connection.cursor() as cursor:
        cursor.execute(sql, params or [])
        return cursor.rowcount


def llamar(sql, params=None):

    with connection.cursor() as cursor:
        cursor.execute(sql, params or [])
        while cursor.description is None:
            if not cursor.nextset():
                return []
        columnas = [c[0] for c in cursor.description]
        return [dict(zip(columnas, fila)) for fila in cursor.fetchall()]


def mensaje_sql(error):
    coincidencias = re.findall(r"\[SQL Server\](.*?) \(\d+\)", str(error))
    if coincidencias:
        return coincidencias[0].strip()
    return 'La base de datos rechazo la operacion.'
