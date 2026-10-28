-- ============================================================================
-- SCRIPT AI 02: Generación y Almacenamiento Vectorial de Embeddings
-- ============================================================================

USE BD_SoporteTecnico;
GO

PRINT 'Iniciando generación de embeddings con AI_GENERATE_EMBEDDINGS...';

UPDATE ArticulosSoporte
SET EmbeddingContenido = AI_GENERATE_EMBEDDINGS(Contenido, OllamaEmbeddings)
WHERE EstadoActivo = 1;
GO

-- Verificación de la columna vectorial
SELECT 
    ArticuloID, 
    Titulo, 
    EmbeddingContenido
FROM ArticulosSoporte;
GO

PRINT 'Embeddings vectoriales generados y almacenados con éxito.';
GO
