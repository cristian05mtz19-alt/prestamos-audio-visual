USE PrestamosAV
GO
select * from Solicitantes

DROP TABLE IF EXISTS Incidencias
DROP TABLE IF EXISTS Prestamos
DROP TABLE IF EXISTS DetalleReservas
DROP TABLE IF EXISTS Reservas
DROP TABLE IF EXISTS Equipos
DROP TABLE IF EXISTS Categorias
DROP TABLE IF EXISTS Solicitantes_Documentos
DROP TABLE IF EXISTS Solicitantes
DROP TABLE IF EXISTS AuditoriaReservas
DROP TABLE IF EXISTS AuditoriaPrestamos
DROP TABLE IF EXISTS AuditoriaEquipos
DROP TABLE IF EXISTS LogErrores
DROP TABLE IF EXISTS Prestamos_Pivot_Categoria

GO

CREATE SEQUENCE SeqFolioReserva
AS BIGINT
START WITH 100001
INCREMENT BY 1
MINVALUE 100001
MAXVALUE 999999999

CREATE TABLE Solicitantes (
IdSolicitante INT IDENTITY(1,1) PRIMARY KEY,
Nombre NVARCHAR(100) NOT NULL,
Correo VARCHAR(150) NOT NULL,
UsuarioDjango INT NULL
)

CREATE TABLE Solicitantes_Documentos (
IdSolicitante INT PRIMARY KEY,
Documento VARBINARY(8000),
FOREIGN KEY (IdSolicitante) REFERENCES Solicitantes(IdSolicitante)
)

CREATE TABLE Categorias (
IdCategoria INT IDENTITY(1,1) PRIMARY KEY,
Nombre NVARCHAR(80) NOT NULL UNIQUE
)

CREATE TABLE Equipos (
IdEquipo INT IDENTITY(1,1) PRIMARY KEY,
IdCategoria INT NOT NULL,
Inventario VARCHAR(30) NOT NULL UNIQUE,
Estado VARCHAR(20) NOT NULL DEFAULT 'Disponible' CHECK (Estado IN ('Disponible', 'Prestado', 'En revision', 'Baja')),
Stock INT NOT NULL DEFAULT 1 CHECK (Stock >= 0),
FOREIGN KEY (IdCategoria) REFERENCES Categorias(IdCategoria)
)

CREATE TABLE Reservas (
IdReserva INT IDENTITY(1,1) PRIMARY KEY,
Folio BIGINT NOT NULL UNIQUE,
IdSolicitante INT NOT NULL,
Inicio DATETIME2 NOT NULL,
Fin DATETIME2 NOT NULL,
Estado VARCHAR(20) NOT NULL DEFAULT 'Solicitada' CHECK (Estado IN ('Solicitada', 'Confirmada', 'Cancelada', 'Finalizada')), CHECK (Fin > Inicio),
FOREIGN KEY (IdSolicitante) REFERENCES Solicitantes(IdSolicitante)
)

CREATE TABLE DetalleReservas (
IdDetalle INT IDENTITY(1,1) PRIMARY KEY,
IdReserva INT NOT NULL,
IdEquipo INT NOT NULL,
Cantidad INT NOT NULL DEFAULT 1 CHECK (Cantidad >= 1), 
UNIQUE (IdReserva, IdEquipo),
FOREIGN KEY (IdReserva) REFERENCES Reservas(IdReserva),
FOREIGN KEY (IdEquipo) REFERENCES Equipos(IdEquipo)
)

CREATE TABLE Prestamos (
IdPrestamo INT IDENTITY(1,1) PRIMARY KEY,
IdDetalle INT NOT NULL UNIQUE,
Entrega DATETIME2 NOT NULL,
Devolucion DATETIME2 NULL, CHECK (Devolucion IS NULL OR Devolucion >= Entrega),
FOREIGN KEY (IdDetalle) REFERENCES DetalleReservas(IdDetalle)
)

CREATE TABLE Incidencias (
IdIncidencia INT IDENTITY(1,1) PRIMARY KEY,
IdPrestamo INT NOT NULL,
IdEquipo INT NOT NULL,
Fecha DATETIME2 NOT NULL DEFAULT GETDATE(),
Descripcion VARBINARY(8000) NOT NULL,
FOREIGN KEY (IdPrestamo) REFERENCES Prestamos(IdPrestamo),
FOREIGN KEY (IdEquipo) REFERENCES Equipos(IdEquipo)
)

CREATE TABLE LogErrores (
IdError INT IDENTITY(1,1) PRIMARY KEY,
Procedimiento VARCHAR(100),
NumeroError INT,
Mensaje VARCHAR(2000),
Usuario VARCHAR(100),
Fecha DATETIME DEFAULT GETDATE()
)

GO


INSERT INTO Categorias (Nombre) VALUES
('Audio'),
('Video'),
('Iluminacion')

INSERT INTO Equipos (IdCategoria, Inventario, Estado, Stock) VALUES
(2, 'CAM-001', 'Disponible', 1),
(2, 'CAM-002', 'Disponible', 3),
(2, 'PRY-001', 'Disponible', 2),
(1, 'MIC-001', 'Disponible', 8),
(1, 'MIC-002', 'Disponible', 4),
(1, 'BOC-001', 'Disponible', 5)

INSERT INTO Equipos (IdCategoria, Inventario, Estado, Stock) VALUES
(3, 'LUZ-001', 'Disponible', 6),
(3, 'LUZ-002', 'Baja', 2)

INSERT INTO Solicitantes (Nombre, Correo) VALUES
('Ana Lopez', 'ana.lopez@escuela.mx'),
('Luis Perez', 'luis.perez@escuela.mx'),
('Marta Ruiz', 'marta.ruiz@escuela.mx')

INSERT INTO Reservas (Folio, IdSolicitante, Inicio, Fin, Estado) VALUES
(NEXT VALUE FOR SeqFolioReserva, 1, '2026-12-01 10:00', '2026-12-01 12:00', 'Confirmada')

INSERT INTO DetalleReservas (IdReserva, IdEquipo) VALUES
(1, 1)

INSERT INTO Reservas (Folio, IdSolicitante, Inicio, Fin, Estado) VALUES (NEXT VALUE FOR SeqFolioReserva, 1, '2026-09-03 09:00', '2026-09-03 11:00', 'Finalizada')
INSERT INTO Reservas (Folio, IdSolicitante, Inicio, Fin, Estado) VALUES (NEXT VALUE FOR SeqFolioReserva, 2, '2026-09-10 10:00', '2026-09-10 12:00', 'Finalizada')
INSERT INTO Reservas (Folio, IdSolicitante, Inicio, Fin, Estado) VALUES (NEXT VALUE FOR SeqFolioReserva, 3, '2026-09-17 14:00', '2026-09-17 16:00', 'Finalizada')
INSERT INTO Reservas (Folio, IdSolicitante, Inicio, Fin, Estado) VALUES (NEXT VALUE FOR SeqFolioReserva, 1, '2026-10-01 09:00', '2026-10-01 11:00', 'Finalizada')
INSERT INTO Reservas (Folio, IdSolicitante, Inicio, Fin, Estado) VALUES (NEXT VALUE FOR SeqFolioReserva, 2, '2026-10-08 10:00', '2026-10-08 13:00', 'Finalizada')
INSERT INTO Reservas (Folio, IdSolicitante, Inicio, Fin, Estado) VALUES (NEXT VALUE FOR SeqFolioReserva, 3, '2026-10-15 09:00', '2026-10-15 10:00', 'Finalizada')
INSERT INTO Reservas (Folio, IdSolicitante, Inicio, Fin, Estado) VALUES (NEXT VALUE FOR SeqFolioReserva, 1, '2026-10-22 15:00', '2026-10-22 17:00', 'Finalizada')
INSERT INTO Reservas (Folio, IdSolicitante, Inicio, Fin, Estado) VALUES (NEXT VALUE FOR SeqFolioReserva, 1, '2026-10-29 16:00', '2026-10-29 18:00', 'Finalizada')
INSERT INTO Reservas (Folio, IdSolicitante, Inicio, Fin, Estado) VALUES (NEXT VALUE FOR SeqFolioReserva, 2, '2026-11-03 09:00', '2026-11-03 11:00', 'Finalizada')
INSERT INTO Reservas (Folio, IdSolicitante, Inicio, Fin, Estado) VALUES (NEXT VALUE FOR SeqFolioReserva, 3, '2026-11-05 10:00', '2026-11-05 12:00', 'Finalizada')
INSERT INTO Reservas (Folio, IdSolicitante, Inicio, Fin, Estado) VALUES (NEXT VALUE FOR SeqFolioReserva, 1, '2026-11-10 08:00', '2026-11-10 10:00', 'Finalizada')
INSERT INTO Reservas (Folio, IdSolicitante, Inicio, Fin, Estado) VALUES (NEXT VALUE FOR SeqFolioReserva, 2, '2026-11-12 13:00', '2026-11-12 15:00', 'Finalizada')
INSERT INTO Reservas (Folio, IdSolicitante, Inicio, Fin, Estado) VALUES (NEXT VALUE FOR SeqFolioReserva, 3, '2026-11-17 09:00', '2026-11-17 12:00', 'Finalizada')
INSERT INTO Reservas (Folio, IdSolicitante, Inicio, Fin, Estado) VALUES (NEXT VALUE FOR SeqFolioReserva, 3, '2026-11-19 09:00', '2026-11-19 10:00', 'Finalizada')

INSERT INTO DetalleReservas (IdReserva, IdEquipo) VALUES
(2, 1),
(3, 4),
(4, 7),
(5, 2),
(6, 3),
(7, 5),
(8, 6),
(9, 7),
(10, 1),
(11, 2),
(12, 4),
(13, 7),
(14, 3),
(15, 7)

INSERT INTO Prestamos (IdDetalle, Entrega, Devolucion) VALUES
(2, '2026-09-03 09:05', '2026-09-03 10:50'),
(3, '2026-09-10 10:05', '2026-09-10 12:30'),
(4, '2026-09-17 14:05', '2026-09-17 15:40'),
(5, '2026-10-01 09:05', '2026-10-01 11:00'),
(6, '2026-10-08 10:05', '2026-10-08 14:10'),
(7, '2026-10-15 09:05', '2026-10-15 09:50'),
(8, '2026-10-22 15:05', '2026-10-22 19:30'),
(9, '2026-10-29 16:05', '2026-10-29 17:45'),
(10, '2026-11-03 09:05', '2026-11-03 10:45'),
(11, '2026-11-05 10:05', '2026-11-05 12:40'),
(12, '2026-11-10 08:05', '2026-11-10 09:55'),
(13, '2026-11-12 13:05', '2026-11-12 15:20'),
(14, '2026-11-17 09:05', '2026-11-17 11:50'),
(15, '2026-11-19 09:05', '2026-11-19 09:40')

GO


CREATE TABLE AuditoriaReservas (
IdRegistro INT IDENTITY(1,1) PRIMARY KEY,
IdReserva INT,
Operacion VARCHAR(10),
Fecha DATETIME DEFAULT GETDATE(),
Usuario VARCHAR(100) DEFAULT SYSTEM_USER,
EstadoAnterior VARCHAR(20),
EstadoNuevo VARCHAR(20),
InicioAnterior DATETIME2,
InicioNuevo DATETIME2,
FinAnterior DATETIME2,
FinNuevo DATETIME2
)

CREATE TABLE AuditoriaPrestamos (
IdRegistro INT IDENTITY(1,1) PRIMARY KEY,
IdPrestamo INT,
Operacion VARCHAR(10),
Fecha DATETIME DEFAULT GETDATE(),
Usuario VARCHAR(100) DEFAULT SYSTEM_USER,
EntregaAnterior DATETIME2,
EntregaNueva DATETIME2,
DevolucionAnterior DATETIME2,
DevolucionNueva DATETIME2
)

CREATE TABLE AuditoriaEquipos (
IdRegistro INT IDENTITY(1,1) PRIMARY KEY,
IdEquipo INT,
Operacion VARCHAR(10),
Fecha DATETIME DEFAULT GETDATE(),
Usuario VARCHAR(100) DEFAULT SYSTEM_USER,
Inventario VARCHAR(30),
EstadoAnterior VARCHAR(20),
EstadoNuevo VARCHAR(20)
)

GO


--1. TRIGGERS

GO
CREATE TRIGGER InsercionReserva
ON Reservas
AFTER INSERT
AS
BEGIN

INSERT INTO AuditoriaReservas
(IdReserva, Operacion, EstadoNuevo, InicioNuevo, FinNuevo)

SELECT IdReserva, 'INSERT', Estado, Inicio, Fin
FROM inserted

END

GO

GO
CREATE TRIGGER EliminacionReserva
ON Reservas
AFTER DELETE
AS
BEGIN

INSERT INTO AuditoriaReservas
(IdReserva, Operacion, EstadoAnterior, InicioAnterior, FinAnterior)

SELECT IdReserva, 'DELETE', Estado, Inicio, Fin
FROM deleted

END

GO

GO
CREATE TRIGGER ActualizacionReserva
ON Reservas
AFTER UPDATE
AS
BEGIN

INSERT INTO AuditoriaReservas
(IdReserva, Operacion, EstadoAnterior, EstadoNuevo,
InicioAnterior, InicioNuevo, FinAnterior, FinNuevo)

SELECT inserted.IdReserva, 'UPDATE',
deleted.Estado, inserted.Estado,
deleted.Inicio, inserted.Inicio,
deleted.Fin, inserted.Fin

FROM inserted
INNER JOIN deleted
ON inserted.IdReserva = deleted.IdReserva

END

GO

GO
CREATE TRIGGER InsercionPrestamo
ON Prestamos
AFTER INSERT
AS
BEGIN

INSERT INTO AuditoriaPrestamos
(IdPrestamo, Operacion, EntregaNueva, DevolucionNueva)

SELECT IdPrestamo, 'INSERT', Entrega, Devolucion
FROM inserted

END

GO

GO
CREATE TRIGGER EliminacionPrestamo
ON Prestamos
AFTER DELETE
AS
BEGIN

INSERT INTO AuditoriaPrestamos
(IdPrestamo, Operacion, EntregaAnterior, DevolucionAnterior)

SELECT IdPrestamo, 'DELETE', Entrega, Devolucion
FROM deleted

END

GO

GO
CREATE TRIGGER ActualizacionPrestamo
ON Prestamos
AFTER UPDATE
AS
BEGIN

INSERT INTO AuditoriaPrestamos
(IdPrestamo, Operacion, EntregaAnterior, EntregaNueva,
DevolucionAnterior, DevolucionNueva)

SELECT inserted.IdPrestamo, 'UPDATE',
deleted.Entrega, inserted.Entrega,
deleted.Devolucion, inserted.Devolucion

FROM inserted
INNER JOIN deleted
ON inserted.IdPrestamo = deleted.IdPrestamo

END

GO

GO
CREATE TRIGGER InsercionEquipo
ON Equipos
AFTER INSERT
AS
BEGIN

INSERT INTO AuditoriaEquipos
(IdEquipo, Operacion, Inventario, EstadoNuevo)

SELECT IdEquipo, 'INSERT', Inventario, Estado
FROM inserted

END

GO

GO
CREATE TRIGGER EliminacionEquipo
ON Equipos
AFTER DELETE
AS
BEGIN

INSERT INTO AuditoriaEquipos
(IdEquipo, Operacion, Inventario, EstadoAnterior)

SELECT IdEquipo, 'DELETE', Inventario, Estado
FROM deleted

END

GO

GO
CREATE TRIGGER ActualizacionEquipo
ON Equipos
AFTER UPDATE
AS
BEGIN

INSERT INTO AuditoriaEquipos
(IdEquipo, Operacion, Inventario, EstadoAnterior, EstadoNuevo)

SELECT inserted.IdEquipo, 'UPDATE', inserted.Inventario,
deleted.Estado, inserted.Estado

FROM inserted
INNER JOIN deleted
ON inserted.IdEquipo = deleted.IdEquipo

END

GO

GO
CREATE TRIGGER IncidenciaEquipoRevision
ON Incidencias
AFTER INSERT
AS
BEGIN

UPDATE Equipos
SET Estado = 'En revision'
WHERE IdEquipo IN (SELECT IdEquipo FROM inserted)

END

GO


--2. TRANSACCIONES

BEGIN TRANSACTION

UPDATE Categorias
SET Nombre = 'Iluminacion'
WHERE IdCategoria = 3

COMMIT TRANSACTION

BEGIN TRANSACTION

UPDATE Categorias
SET Nombre = 'Otra categoria'
WHERE IdCategoria = 3

ROLLBACK TRANSACTION


BEGIN TRANSACTION

INSERT INTO Reservas (Folio, IdSolicitante, Inicio, Fin) VALUES
(NEXT VALUE FOR SeqFolioReserva, 2, '2026-12-02 09:00', '2026-12-02 11:00')

INSERT INTO DetalleReservas (IdReserva, IdEquipo, Cantidad) VALUES
(16, 3, 2)

COMMIT TRANSACTION

BEGIN TRANSACTION

INSERT INTO Reservas (Folio, IdSolicitante, Inicio, Fin) VALUES
(NEXT VALUE FOR SeqFolioReserva, 3, '2026-12-02 10:00', '2026-12-02 12:00')

INSERT INTO DetalleReservas (IdReserva, IdEquipo, Cantidad) VALUES
(17, 3, 1)


ROLLBACK TRANSACTION



--3. PROCEDIMIENTOS ALMACENADOS

GO
CREATE PROCEDURE SolicitarReserva
@IdSolicitante INT,
@Inicio DATETIME2,
@Fin DATETIME2,
@Usuario VARCHAR(100),
@IdEquipo1 INT,
@IdEquipo2 INT = NULL,
@IdEquipo3 INT = NULL,
@IdEquipo4 INT = NULL,
@IdEquipo5 INT = NULL,
@Cantidad1 INT = 1,
@Cantidad2 INT = 1,
@Cantidad3 INT = 1,
@Cantidad4 INT = 1,
@Cantidad5 INT = 1
AS
BEGIN

BEGIN TRY

BEGIN TRANSACTION

INSERT INTO Reservas (Folio, IdSolicitante, Inicio, Fin)
VALUES (NEXT VALUE FOR SeqFolioReserva, @IdSolicitante, @Inicio, @Fin)

INSERT INTO DetalleReservas (IdReserva, IdEquipo, Cantidad)
SELECT IdReserva, @IdEquipo1, @Cantidad1 FROM Reservas WHERE IdReserva = (SELECT MAX(IdReserva) FROM Reservas)
INSERT INTO DetalleReservas (IdReserva, IdEquipo, Cantidad)
SELECT IdReserva, @IdEquipo2, @Cantidad2 FROM Reservas WHERE IdReserva = (SELECT MAX(IdReserva) FROM Reservas) AND  @IdEquipo2 IS NOT NULL
INSERT INTO DetalleReservas (IdReserva, IdEquipo, Cantidad)
SELECT IdReserva, @IdEquipo3, @Cantidad3 FROM Reservas WHERE IdReserva = (SELECT MAX(IdReserva) FROM Reservas) AND  @IdEquipo3 IS NOT NULL
INSERT INTO DetalleReservas (IdReserva, IdEquipo, Cantidad)
SELECT IdReserva, @IdEquipo4, @Cantidad4 FROM Reservas WHERE IdReserva = (SELECT MAX(IdReserva) FROM Reservas) AND  @IdEquipo4 IS NOT NULL
INSERT INTO DetalleReservas (IdReserva, IdEquipo, Cantidad)
SELECT IdReserva, @IdEquipo5, @Cantidad5 FROM Reservas WHERE IdReserva = (SELECT MAX(IdReserva) FROM Reservas) AND  @IdEquipo5 IS NOT NULL

COMMIT TRANSACTION

SELECT 1 AS Exito, 'Reserva solicitada' AS Mensaje

END TRY

BEGIN CATCH

IF @@TRANCOUNT > 0
ROLLBACK TRANSACTION

INSERT INTO LogErrores (Procedimiento, Mensaje, Usuario)
VALUES ('SolicitarReserva', 'No se pudo solicitar la reserva', @Usuario)

SELECT 0 AS Exito, 'No se pudo solicitar la reserva' AS Mensaje

END CATCH

END

GO

EXEC SolicitarReserva @IdSolicitante = 2, @Inicio = '2026-12-01 11:00', @Fin = '2026-12-01 13:00', @Usuario = 'encargado1', @IdEquipo1 = 1, @Cantidad1 = 1

EXEC SolicitarReserva @IdSolicitante = 3, @Inicio = '2026-12-01 12:00', @Fin = '2026-12-01 13:00', @Usuario = 'encargado1', @IdEquipo1 = 1, @Cantidad1 = 1

EXEC SolicitarReserva @IdSolicitante = 2, @Inicio = '2026-12-01 11:00', @Fin = '2026-12-01 13:00', @Usuario = 'encargado1', @IdEquipo1 = 2, @Cantidad1 = 2

GO
CREATE PROCEDURE ConfirmarReserva
@IdReserva INT,
@Usuario VARCHAR(100)
AS
BEGIN


BEGIN TRANSACTION

UPDATE Reservas
SET Estado = 'Confirmada'
WHERE IdReserva = @IdReserva

IF EXISTS (SELECT 1 FROM DetalleReservas AS Detalle1
INNER JOIN Reservas AS Actual ON Detalle1.IdReserva = Actual.IdReserva
INNER JOIN Equipos ON Detalle1.IdEquipo = Equipos.IdEquipo
WHERE Detalle1.IdReserva = @IdReserva
AND (Detalle1.Cantidad > Equipos.Stock
OR Detalle1.Cantidad + (SELECT SUM(Detalle2.Cantidad) FROM DetalleReservas AS Detalle2
INNER JOIN Reservas AS Otra ON Detalle2.IdReserva = Otra.IdReserva
WHERE Detalle2.IdEquipo = Detalle1.IdEquipo
AND Otra.IdReserva <> @IdReserva
AND Otra.Estado = 'Confirmada'
AND Otra.Inicio < Actual.Fin
AND Otra.Fin > Actual.Inicio) > Equipos.Stock))
BEGIN
ROLLBACK TRANSACTION
SELECT 0 AS Exito, 'Conflicto de horario: no hay unidades suficientes' AS Mensaje
END
ELSE
BEGIN
COMMIT TRANSACTION
SELECT 1 AS Exito, 'Reserva confirmada' AS Mensaje
END

END

GO

EXEC ConfirmarReserva @IdReserva = 18, @Usuario = 'encargado1'

EXEC ConfirmarReserva @IdReserva = 19, @Usuario = 'encargado1'

EXEC ConfirmarReserva @IdReserva = 20, @Usuario = 'encargado1'

GO
CREATE PROCEDURE EntregarEquipo
@IdDetalle INT,
@Usuario VARCHAR(100)
AS
BEGIN

IF EXISTS (SELECT 1 FROM DetalleReservas
INNER JOIN Reservas ON DetalleReservas.IdReserva = Reservas.IdReserva
INNER JOIN Equipos ON DetalleReservas.IdEquipo = Equipos.IdEquipo
WHERE DetalleReservas.IdDetalle = @IdDetalle
AND Reservas.Estado = 'Confirmada'
AND Equipos.Estado = 'Disponible')
BEGIN
INSERT INTO Prestamos (IdDetalle, Entrega)
VALUES (@IdDetalle, GETDATE())
SELECT 1 AS Exito, 'Equipo entregado' AS Mensaje
END
ELSE
BEGIN
SELECT 0 AS Exito, 'No se puede entregar el equipo' AS Mensaje
END

END

GO

EXEC EntregarEquipo @IdDetalle = 19, @Usuario = 'encargado1'

GO
CREATE PROCEDURE RegistrarDevolucion
@IdPrestamo INT,
@Usuario VARCHAR(100),
@Descripcion VARCHAR(500) = NULL
AS
BEGIN

UPDATE Prestamos
SET Devolucion = GETDATE()
WHERE IdPrestamo = @IdPrestamo

IF @Descripcion IS NOT NULL
BEGIN
INSERT INTO Incidencias (IdPrestamo, IdEquipo, Descripcion)
SELECT Prestamos.IdPrestamo, DetalleReservas.IdEquipo,
CONVERT(VARBINARY(8000), @Descripcion)
FROM Prestamos
INNER JOIN DetalleReservas ON Prestamos.IdDetalle = DetalleReservas.IdDetalle
WHERE Prestamos.IdPrestamo = @IdPrestamo
END

UPDATE Reservas
SET Estado = 'Finalizada'
WHERE IdReserva IN (SELECT DetalleReservas.IdReserva FROM DetalleReservas
INNER JOIN Prestamos ON DetalleReservas.IdDetalle = Prestamos.IdDetalle
WHERE Prestamos.IdPrestamo = @IdPrestamo)
AND IdReserva NOT IN (SELECT DetalleReservas.IdReserva FROM DetalleReservas
LEFT JOIN Prestamos ON DetalleReservas.IdDetalle = Prestamos.IdDetalle
WHERE Prestamos.Devolucion IS NULL)

SELECT 1 AS Exito, 'Devolucion registrada' AS Mensaje

END

GO

EXEC RegistrarDevolucion @IdPrestamo = 15, @Usuario = 'encargado1'


--5. SECUENCIAS Y FRAGMENTACION

SELECT IdReserva, Folio FROM Reservas


CREATE TABLE Prestamos_Pivot_Categoria (
Categoria NVARCHAR(80),
Enero INT,
Febrero INT,
Marzo INT,
Abril INT,
Mayo INT,
Junio INT,
Julio INT,
Agosto INT,
Septiembre INT,
Octubre INT,
Noviembre INT,
Diciembre INT
)

INSERT INTO Prestamos_Pivot_Categoria
SELECT * FROM (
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



--6. TECNICAS AVANZADAS

GO
CREATE PROCEDURE ClasificarDevoluciones
AS
BEGIN

SELECT Reservas.Folio, Reservas.Fin, Prestamos.Devolucion,

CASE
WHEN Prestamos.Devolucion IS NULL THEN 'Pendiente'
WHEN Prestamos.Devolucion <= Reservas.Fin THEN 'A tiempo'
ELSE 'Con retraso'
END AS Clasificacion

FROM Reservas
INNER JOIN DetalleReservas ON Reservas.IdReserva = DetalleReservas.IdReserva
INNER JOIN Prestamos ON DetalleReservas.IdDetalle = Prestamos.IdDetalle

END

GO

EXEC ClasificarDevoluciones

GO
CREATE PROCEDURE ConsultarReservasPrestamos
AS
BEGIN

SELECT Reservas.Folio, Equipos.Inventario, Prestamos.Entrega, Prestamos.Devolucion
FROM Reservas
INNER JOIN DetalleReservas ON Reservas.IdReserva = DetalleReservas.IdReserva
INNER JOIN Prestamos ON DetalleReservas.IdDetalle = Prestamos.IdDetalle
INNER JOIN Equipos ON DetalleReservas.IdEquipo = Equipos.IdEquipo

END

GO

EXEC ConsultarReservasPrestamos

GO
CREATE PROCEDURE RankingCategorias
AS
BEGIN

SELECT Categorias.Nombre, COUNT(Prestamos.IdPrestamo) AS TotalPrestamos,
DENSE_RANK() OVER (ORDER BY COUNT(Prestamos.IdPrestamo) DESC) AS Posicion
FROM Categorias
INNER JOIN Equipos ON Categorias.IdCategoria = Equipos.IdCategoria
INNER JOIN DetalleReservas ON Equipos.IdEquipo = DetalleReservas.IdEquipo
INNER JOIN Prestamos ON DetalleReservas.IdDetalle = Prestamos.IdDetalle
GROUP BY Categorias.Nombre

END

GO

EXEC RankingCategorias


--7. INDICES

CREATE INDEX IX_Solicitantes_Correo ON Solicitantes(Correo)
CREATE INDEX IX_Detalle_Equipo ON DetalleReservas(IdEquipo)
CREATE INDEX IX_Reservas_Periodo ON Reservas(Estado, Inicio, Fin)

SET STATISTICS TIME OFF
SET STATISTICS IO OFF


--8. MANEJO DE ERRORES

BEGIN TRY

BEGIN TRANSACTION

UPDATE Reservas
SET Fin = '2026-12-01 08:00'
WHERE IdReserva = 1

COMMIT TRANSACTION

END TRY

BEGIN CATCH

IF @@TRANCOUNT > 0
ROLLBACK TRANSACTION

PRINT 'Rollback aplicado'

INSERT INTO LogErrores (Procedimiento, Mensaje, Usuario)
VALUES ('Prueba', 'Fin anterior al inicio de la reserva', 'encargado1')

END CATCH


--9. SEGURIDAD Y CIFRADO

GO
CREATE MASTER KEY
ENCRYPTION BY PASSWORD = 'Seguridad123$Fuerte'

GO
CREATE CERTIFICATE CertificadoDatos
WITH SUBJECT = 'Certificado para cifrar'

GO
CREATE SYMMETRIC KEY ClaveDatos
WITH ALGORITHM = AES_256
ENCRYPTION BY CERTIFICATE CertificadoDatos

GO
OPEN SYMMETRIC KEY ClaveDatos
DECRYPTION BY CERTIFICATE CertificadoDatos

INSERT INTO Solicitantes_Documentos (IdSolicitante, Documento) VALUES
(1, ENCRYPTBYKEY(KEY_GUID('ClaveDatos'), 'INE LOPA900101MDFRPN01')),
(2, ENCRYPTBYKEY(KEY_GUID('ClaveDatos'), 'INE PELU850315HDFRRS02')),
(3, ENCRYPTBYKEY(KEY_GUID('ClaveDatos'), 'INE RUMA920720MDFZRT03'))

SELECT IdSolicitante,
CONVERT(VARCHAR(50), DECRYPTBYKEY(Documento)) AS Documento
FROM Solicitantes_Documentos