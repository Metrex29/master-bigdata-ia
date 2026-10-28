USE SoporteInteligenteDB;
GO

-- 1. Creamos un procedimiento para hablar con el modelo generativo (phi3)
CREATE OR ALTER PROCEDURE sp_GenerarRespuestaRAG
    @Prompt NVARCHAR(MAX),
    @RespuestaSalida NVARCHAR(MAX) OUTPUT
AS
BEGIN
    DECLARE @Object INT;
    DECLARE @ResponseText NVARCHAR(MAX);
    DECLARE @Url NVARCHAR(255) = 'http://localhost:11434/api/generate';

    -- Preparamos el paquete para phi3 (stream: false es clave para que SQL Server espere la respuesta completa)
    DECLARE @Payload NVARCHAR(MAX) = JSON_MODIFY(
        JSON_MODIFY(
            JSON_MODIFY('{}', '$.model', 'phi3'), 
        '$.prompt', @Prompt), 
    '$.stream', CAST(0 AS BIT));

    EXEC sp_OACreate 'MSXML2.ServerXMLHTTP', @Object OUT;
    -- Aumentamos el tiempo de espera (Timeout) porque phi3 tiene que "escribir" texto y tarda un poco más
    EXEC sp_OAMethod @Object, 'setTimeouts', NULL, 5000, 5000, 60000, 60000;
    EXEC sp_OAMethod @Object, 'open', NULL, 'POST', @Url, 'false';
    EXEC sp_OAMethod @Object, 'setRequestHeader', NULL, 'Content-Type', 'application/json';
    EXEC sp_OAMethod @Object, 'send', NULL, @Payload;

    CREATE TABLE #Response (JsonText NVARCHAR(MAX));
    INSERT INTO #Response (JsonText)
    EXEC sp_OAGetProperty @Object, 'responseText';

    SELECT @ResponseText = JsonText FROM #Response;
    DROP TABLE #Response;
    EXEC sp_OADestroy @Object;

    -- Extraemos el texto generado por la IA
    SET @RespuestaSalida = JSON_VALUE(@ResponseText, '$.response');
END;
GO

-- =========================================================================================
-- 2. EJECUCIÓN DEL PIPELINE RAG COMPLETO
-- =========================================================================================
DECLARE @ConsultaUsuario NVARCHAR(MAX) = N'Hola, resulta que las consultas se me quedan colgadas y se cancelan solas diciendo algo de una víctima de bloqueo mutuo. ¿Qué hago?';
DECLARE @VectorBusqueda VECTOR(384);
DECLARE @Contexto NVARCHAR(MAX);
DECLARE @PromptFinal NVARCHAR(MAX);
DECLARE @RespuestaIA NVARCHAR(MAX);

-- A. Convertir la pregunta a vector (con all-minilm)
EXEC sp_GenerarEmbeddingOllama @Texto = @ConsultaUsuario, @VectorSalida = @VectorBusqueda OUTPUT;

-- B. Recuperar el artículo más relevante (R - Retrieval)
SELECT TOP 1 
    @Contexto = CONCAT('Título del error: ', Titulo, '. Pasos para solucionarlo: ', Solucion)
FROM ArticulosSoporte
ORDER BY VECTOR_DISTANCE('cosine', @VectorBusqueda, VectorSintomas) ASC;

-- C. Construir el Prompt (A - Augmented)
SET @PromptFinal = CONCAT(
    'Eres un asistente de soporte técnico experto en bases de datos. ',
    'El usuario te ha preguntado esto: "', @ConsultaUsuario, '". ',
    'Basándote ÚNICAMENTE en la siguiente información de la empresa, redacta una respuesta clara, amable y sin inventar nada nuevo para ayudarle. ',
    'Información oficial de la empresa: ', @Contexto
);

-- D. Generar la respuesta humana (G - Generation con phi3)
EXEC sp_GenerarRespuestaRAG @Prompt = @PromptFinal, @RespuestaSalida = @RespuestaIA OUTPUT;

-- E. Mostrar el resultado mágico
SELECT 
    @ConsultaUsuario AS [Lo que preguntó el usuario],
    @Contexto AS [Información técnica que encontró el motor],
    @RespuestaIA AS [Respuesta redactada por la IA (phi3)];
GO