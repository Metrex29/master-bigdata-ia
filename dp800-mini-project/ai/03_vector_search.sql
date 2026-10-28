-- ============================================================================
-- SCRIPT AI 03: Motor de Búsqueda Semántica Vectorial (Nivel 2)
-- ============================================================================

USE BD_SoporteTecnico;
GO

-- 1. Crear Stored Procedure de Búsqueda Semántica con Distancia Coseno
CREATE OR ALTER PROCEDURE sp_BuscarSoporteSemantico
    @TextoConsulta NVARCHAR(MAX),
    @TopK INT = 5
AS
BEGIN
    SET NOCOUNT ON;

    -- Generar el vector embedding de la consulta del usuario al vuelo
    DECLARE @QueryVector VECTOR(768);
    SET @QueryVector = AI_GENERATE_EMBEDDINGS(@TextoConsulta, OllamaEmbeddings);

    -- Ejecutar Vector Search utilizando VECTOR_DISTANCE con similitud Coseno
    SELECT TOP (@TopK)
        a.ArticuloID,
        a.Titulo,
        c.Nombre AS Categoria,
        a.Contenido,
        CAST((1.0 - VECTOR_DISTANCE('cosine', a.EmbeddingContenido, @QueryVector)) * 100 AS DECIMAL(5,2)) AS PorcentajeSimilitud
    FROM ArticulosSoporte a
    INNER JOIN Categorias c ON a.CategoriaID = c.CategoriaID
    WHERE a.EstadoActivo = 1 AND a.EmbeddingContenido IS NOT NULL
    ORDER BY VECTOR_DISTANCE('cosine', a.EmbeddingContenido, @QueryVector) ASC;
END;
GO

-- 2. DEMOSTRACIÓN COMPARATIVA PARA LA PRESENTACIÓN Y DEMO EN DIRECTO
PRINT '====================================================================';
PRINT 'DEMO 1: BÚSQUEDA TRADICIONAL CON LIKE (Devuelve 0 resultados)';
PRINT '====================================================================';
SELECT ArticuloID, Titulo, Contenido 
FROM ArticulosSoporte 
WHERE Contenido LIKE '%no me deja consultar tablas%';
GO

PRINT '====================================================================';
PRINT 'DEMO 2: BÚSQUEDA SEMÁNTICA VECTORIAL CON IA (Devuelve el ranking conceptual)';
PRINT '====================================================================';
EXEC sp_BuscarSoporteSemantico @TextoConsulta = N'no me deja consultar tablas', @TopK = 5;
GO
