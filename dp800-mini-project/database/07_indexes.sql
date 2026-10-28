-- ============================================================================
-- SCRIPT 07: Optimización de Consultas y Análisis de Execution Plan
-- ============================================================================

USE BD_SoporteTecnico;
GO

-- 1. Limpiar índices previos si existen
IF EXISTS (SELECT name FROM sys.indexes WHERE name = 'IX_Articulos_Categoria_Estado')
    DROP INDEX IX_Articulos_Categoria_Estado ON ArticulosSoporte;
GO

-- 2. DEMOSTRACIÓN - ESTADO INICIAL (Table Scan)
SET STATISTICS IO ON;
SET STATISTICS TIME ON;

PRINT '=== PRUEBA 1: ANTES (Table Scan) ===';
SELECT ArticuloID, Titulo, FechaCreacion
FROM ArticulosSoporte
WHERE CategoriaID = 1 AND EstadoActivo = 1;
GO

-- 3. APLICAR OPTIMIZACIÓN: Crear Índice No Agrupado Compuesto e Incluido
CREATE NONCLUSTERED INDEX IX_Articulos_Categoria_Estado
ON ArticulosSoporte (CategoriaID, EstadoActivo)
INCLUDE (Titulo, FechaCreacion);
GO

-- 4. DEMOSTRACIÓN - ESTADO OPTIMIZADO (Index Seek)
PRINT '=== PRUEBA 2: DESPUÉS (Index Seek) ===';
SELECT ArticuloID, Titulo, FechaCreacion
FROM ArticulosSoporte
WHERE CategoriaID = 1 AND EstadoActivo = 1;

SET STATISTICS IO OFF;
SET STATISTICS TIME OFF;
GO

PRINT 'Script de optimización listo para ejecutar e inspeccionar Plan de Ejecución.';
GO
