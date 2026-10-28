USE master;
GO
EXEC sp_configure 'show advanced options', 1;
RECONFIGURE;
GO
-- Habilitamos OLE Automation para poder hacer llamadas HTTP sin bloqueo de HTTPS en local
EXEC sp_configure 'Ole Automation Procedures', 1;
RECONFIGURE;
GO

USE SoporteInteligenteDB;
GO

-- 1. Creamos nuestro propio procedimiento para saltar el bloqueo HTTPS y hablar con Ollama
CREATE OR ALTER PROCEDURE sp_GenerarEmbeddingOllama
    @Texto NVARCHAR(MAX),
    @VectorSalida VECTOR(384) OUTPUT
AS
BEGIN
    DECLARE @Object INT;
    DECLARE @ResponseText NVARCHAR(MAX);
    DECLARE @Url NVARCHAR(255) = 'http://localhost:11434/api/embeddings';
    
    -- Preparamos el paquete JSON para Ollama (all-minilm)
    DECLARE @Payload NVARCHAR(MAX) = JSON_MODIFY(JSON_MODIFY('{}', '$.model', 'all-minilm'), '$.prompt', @Texto);
    
    -- Hacemos la llamada HTTP
    EXEC sp_OACreate 'MSXML2.ServerXMLHTTP', @Object OUT;
    EXEC sp_OAMethod @Object, 'open', NULL, 'POST', @Url, 'false';
    EXEC sp_OAMethod @Object, 'setRequestHeader', NULL, 'Content-Type', 'application/json';
    EXEC sp_OAMethod @Object, 'send', NULL, @Payload;
    
    -- Guardamos la respuesta en una tabla temporal
    CREATE TABLE #Response (JsonText NVARCHAR(MAX));
    INSERT INTO #Response (JsonText)
    EXEC sp_OAGetProperty @Object, 'responseText';
    
    SELECT @ResponseText = JsonText FROM #Response;
    DROP TABLE #Response;
    EXEC sp_OADestroy @Object;
    
    -- Extraemos solo el vector matemático del JSON de respuesta
    DECLARE @JsonArray NVARCHAR(MAX) = JSON_QUERY(@ResponseText, '$.embedding');
    SET @VectorSalida = CAST(@JsonArray AS VECTOR(384));
END;
GO

-- 2. Recorremos nuestros artículos y generamos sus vectores uno a uno
DECLARE @ID INT, @TextoArticulo NVARCHAR(MAX), @Vec VECTOR(384);
DECLARE cur CURSOR FOR 
    SELECT ArticuloID, CONCAT(Titulo, '. ', Sintomas) 
    FROM ArticulosSoporte;

OPEN cur;
FETCH NEXT FROM cur INTO @ID, @TextoArticulo;
WHILE @@FETCH_STATUS = 0
BEGIN
    EXEC sp_GenerarEmbeddingOllama @Texto = @TextoArticulo, @VectorSalida = @Vec OUTPUT;
    
    -- Actualizamos la columna VECTOR de la tabla con los números mágicos
    UPDATE ArticulosSoporte SET VectorSintomas = @Vec WHERE ArticuloID = @ID;
    
    FETCH NEXT FROM cur INTO @ID, @TextoArticulo;
END;
CLOSE cur;
DEALLOCATE cur;
GO

-- 3. ¡Comprobamos la magia de los Embeddings!
SELECT 
    ArticuloID, 
    CodigoError, 
    Titulo, 
    CAST(VectorSintomas AS NVARCHAR(MAX)) AS MuestraVector
FROM ArticulosSoporte;
GO