
USE SoporteInteligenteDB;
GO

-- 1. VIEW: Vista consolidada de artículos y sus categorías
CREATE OR ALTER VIEW vw_ResumenArticulos AS
SELECT 
    a.ArticuloID,
    a.CodigoError,
    a.Titulo,
    c.NombreCategoria,
    c.NivelCriticidad,
    u.Nombre AS Autor,
    a.EsConfidencial,
    JSON_VALUE(a.MetadatosJSON, '$.entorno') AS EntornoSistema
FROM ArticulosSoporte a
INNER JOIN Categorias c ON a.CategoriaID = c.CategoriaID
INNER JOIN Usuarios u ON a.AutorID = u.UsuarioID;
GO

-- 2. FUNCTION: Función que calcula el total de artículos por categoría
CREATE OR ALTER FUNCTION fn_ContarArticulosPorCategoria (@CategoriaID INT)
RETURNS INT
AS
BEGIN
    DECLARE @Total INT;
    SELECT @Total = COUNT(*) FROM ArticulosSoporte WHERE CategoriaID = @CategoriaID;
    RETURN ISNULL(@Total, 0);
END;
GO

-- 3. STORED PROCEDURE: Procedimiento para insertar nuevos artículos de soporte
CREATE OR ALTER PROCEDURE sp_InsertarArticulo
    @CodigoError NVARCHAR(50),
    @Titulo NVARCHAR(255),
    @Sintomas NVARCHAR(MAX),
    @Solucion NVARCHAR(MAX),
    @MetadatosJSON NVARCHAR(MAX),
    @EsConfidencial BIT,
    @CategoriaID INT,
    @AutorID INT
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO ArticulosSoporte (CodigoError, Titulo, Sintomas, Solucion, MetadatosJSON, EsConfidencial, CategoriaID, AutorID)
    VALUES (@CodigoError, @Titulo, @Sintomas, @Solucion, @MetadatosJSON, @EsConfidencial, @CategoriaID, @AutorID);
END;
GO

-- 4. TRIGGER: Disparador para auditar modificaciones o inserciones en artículos
CREATE OR ALTER TRIGGER trg_AuditarArticulos
ON ArticulosSoporte
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO LogAuditoriaArticulos (ArticuloID, Accion)
    SELECT i.ArticuloID, 
           CASE WHEN EXISTS(SELECT 1 FROM deleted) THEN 'UPDATE' ELSE 'INSERT' END
    FROM inserted i;
END;
GO