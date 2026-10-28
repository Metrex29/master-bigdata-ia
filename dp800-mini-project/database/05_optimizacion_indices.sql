USE SoporteInteligenteDB;
GO

-- 1. ESTADO INICIAL (Antes de optimizar)
-- Activamos las estadísticas para ver el coste real de la consulta
SET STATISTICS IO ON;
SET STATISTICS TIME ON;

-- Ejecutamos la consulta lenta (hará un Clustered Index Scan)
SELECT ArticuloID, CodigoError, Titulo, FechaCreacion
FROM ArticulosSoporte
WHERE CategoriaID = 2 AND CodigoError = 'ERR-18456';
GO

-- 2. APLICACIÓN DE LA MEJORA (Creación del índice compuesto)
-- Creamos un índice sobre las columnas de búsqueda e incluimos las que mostramos
CREATE NONCLUSTERED INDEX IX_ArticulosSoporte_Categoria_Codigo
ON ArticulosSoporte (CategoriaID, CodigoError)
INCLUDE (Titulo, FechaCreacion);
GO

-- 3. RESULTADO FINAL (Después de optimizar)
-- Volvemos a ejecutar la misma consulta exacta
SELECT ArticuloID, CodigoError, Titulo, FechaCreacion
FROM ArticulosSoporte
WHERE CategoriaID = 2 AND CodigoError = 'ERR-18456';

-- Apagamos las estadísticas para no afectar al resto de scripts
SET STATISTICS IO OFF;
SET STATISTICS TIME OFF;
GO