-- ============================================================================
-- SCRIPT AI 01: Configuración del Modelo Externo en SQL Server 2025
-- ============================================================================

USE BD_SoporteTecnico;
GO

IF EXISTS (SELECT * FROM sys.external_models WHERE name = 'OllamaEmbeddings')
    DROP EXTERNAL MODEL OllamaEmbeddings;
GO

-- Conexión al modelo local de Ollama (nomic-embed-text)
CREATE EXTERNAL MODEL OllamaEmbeddings
WITH (
    LOCATION = 'http://127.0.0.1:11434',
    API_FORMAT = 'Ollama',
    MODEL_TYPE = EMBEDDINGS,
    MODEL = 'nomic-embed-text'
);
GO

PRINT 'External Model OllamaEmbeddings creado correctamente en SQL Server 2025.';
GO
