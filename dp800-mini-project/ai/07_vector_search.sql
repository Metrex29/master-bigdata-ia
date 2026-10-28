USE SoporteInteligenteDB;
GO

DECLARE @ConsultaUsuario NVARCHAR(MAX) = N'no me deja consultar tablas de ventas';
DECLARE @VectorBusqueda VECTOR(384);

-- 1. Generamos el embedding de la pregunta del usuario
EXEC sp_GenerarEmbeddingOllama @Texto = @ConsultaUsuario, @VectorSalida = @VectorBusqueda OUTPUT;

-- 2. Búsqueda Vectorial usando la distancia coseno
SELECT TOP 3
    ArticuloID,
    CodigoError,
    Titulo,
    Sintomas,
    Solucion,
    VECTOR_DISTANCE('cosine', @VectorBusqueda, VectorSintomas) AS DistanciaCoseno,
    (1 - VECTOR_DISTANCE('cosine', @VectorBusqueda, VectorSintomas)) * 100 AS PorcentajeSimilitud
FROM ArticulosSoporte
ORDER BY DistanciaCoseno ASC;