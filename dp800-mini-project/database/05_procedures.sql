-- ============================================================================
-- SCRIPT 05: Procedimientos Almacenados y Consultas Avanzadas T-SQL
-- ============================================================================

USE BD_SoporteTecnico;
GO

-- 1. Stored Procedure para registrar consultas de soporte
CREATE OR ALTER PROCEDURE sp_RegistrarConsulta
    @UsuarioID INT,
    @TextoConsulta NVARCHAR(MAX),
    @MetodoBusqueda NVARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO HistorialConsultas (UsuarioID, TextoConsulta, MetodoBusqueda)
    VALUES (@UsuarioID, @TextoConsulta, @MetodoBusqueda);
END;
GO

-- 2. Consulta Avanzada T-SQL: CTE + Window Functions + FOR JSON PATH
CREATE OR ALTER PROCEDURE sp_ObtenerRankingArticulosJSON
AS
BEGIN
    SET NOCOUNT ON;

    WITH RankingArticulos AS (
        SELECT 
            a.ArticuloID,
            a.Titulo,
            c.Nombre AS Categoria,
            ISNULL(AVG(CAST(v.Puntuacion AS FLOAT)), 0) AS PuntuacionPromedio,
            COUNT(v.ValoracionID) AS NumValoraciones,
            DENSE_RANK() OVER (
                PARTITION BY c.CategoriaID 
                ORDER BY ISNULL(AVG(CAST(v.Puntuacion AS FLOAT)), 0) DESC, COUNT(v.ValoracionID) DESC
            ) AS PosicionEnCategoria
        FROM ArticulosSoporte a
        INNER JOIN Categorias c ON a.CategoriaID = c.CategoriaID
        LEFT JOIN Valoraciones v ON a.ArticuloID = v.ArticuloID
        WHERE a.EstadoActivo = 1
        GROUP BY a.ArticuloID, a.Titulo, c.CategoriaID, c.Nombre
    )
    SELECT 
        ArticuloID,
        Titulo,
        Categoria,
        PuntuacionPromedio,
        PosicionEnCategoria
    FROM RankingArticulos
    ORDER BY Categoria, PosicionEnCategoria
    FOR JSON PATH, ROOT('RankingPorCategoria');
END;
GO

PRINT 'Procedimientos almacenados creados correctamente.';
GO
