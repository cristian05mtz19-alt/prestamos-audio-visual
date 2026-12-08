# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class Solicitantes(models.Model):
    idsolicitante = models.AutoField(db_column='IdSolicitante', primary_key=True) 
    nombre = models.CharField(db_column='Nombre', max_length=100, db_collation='Modern_Spanish_CI_AS')
    correo = models.CharField(db_column='Correo', unique=True, max_length=150, db_collation='Modern_Spanish_CI_AS')  
    usuariodjango = models.IntegerField(db_column='UsuarioDjango', blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'Solicitantes'


class SolicitantesDocumentos(models.Model):
    idsolicitante = models.OneToOneField(Solicitantes, models.DO_NOTHING, db_column='IdSolicitante', primary_key=True)  
    documento = models.BinaryField(db_column='Documento', blank=True, null=True)  

    class Meta:
        managed = False
        db_table = 'Solicitantes_Documentos'


class Categorias(models.Model):
    idcategoria = models.AutoField(db_column='IdCategoria', primary_key=True)  
    nombre = models.CharField(db_column='Nombre', unique=True, max_length=80, db_collation='Modern_Spanish_CI_AS')

    class Meta:
        managed = False
        db_table = 'Categorias'


class Equipos(models.Model):
    idequipo = models.AutoField(db_column='IdEquipo', primary_key=True)  
    idcategoria = models.ForeignKey(Categorias, models.DO_NOTHING, db_column='IdCategoria')  
    inventario = models.CharField(db_column='Inventario', unique=True, max_length=30, db_collation='Modern_Spanish_CI_AS')  
    estado = models.CharField(db_column='Estado', max_length=20, db_collation='Modern_Spanish_CI_AS')  

    class Meta:
        managed = False
        db_table = 'Equipos'


class Reservas(models.Model):
    idreserva = models.AutoField(db_column='IdReserva', primary_key=True)  
    folio = models.BigIntegerField(db_column='Folio', unique=True)  
    idsolicitante = models.ForeignKey(Solicitantes, models.DO_NOTHING, db_column='IdSolicitante')  
    inicio = models.DateTimeField(db_column='Inicio')  
    fin = models.DateTimeField(db_column='Fin')  
    estado = models.CharField(db_column='Estado', max_length=20, db_collation='Modern_Spanish_CI_AS')  

    class Meta:
        managed = False
        db_table = 'Reservas'


class Detallereservas(models.Model):
    iddetalle = models.AutoField(db_column='IdDetalle', primary_key=True)  
    idreserva = models.ForeignKey(Reservas, models.DO_NOTHING, db_column='IdReserva')  
    idequipo = models.ForeignKey(Equipos, models.DO_NOTHING, db_column='IdEquipo')  

    class Meta:
        managed = False
        db_table = 'DetalleReservas'
        unique_together = (('idreserva', 'idequipo'),)


class Prestamos(models.Model):
    idprestamo = models.AutoField(db_column='IdPrestamo', primary_key=True)  
    iddetalle = models.OneToOneField(Detallereservas, models.DO_NOTHING, db_column='IdDetalle')  
    entrega = models.DateTimeField(db_column='Entrega')  
    devolucion = models.DateTimeField(db_column='Devolucion', blank=True, null=True)  

    class Meta:
        managed = False
        db_table = 'Prestamos'


class Incidencias(models.Model):
    idincidencia = models.AutoField(db_column='IdIncidencia', primary_key=True)  
    idprestamo = models.ForeignKey(Prestamos, models.DO_NOTHING, db_column='IdPrestamo')  
    fecha = models.DateTimeField(db_column='Fecha')
    descripcion = models.BinaryField(db_column='Descripcion')  

    class Meta:
        managed = False
        db_table = 'Incidencias'
