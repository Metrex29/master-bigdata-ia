-- ============================================================================
-- SCRIPT 04: Vistas para Reporting y Auditoría
-- ============================================================================

USE BD_SoporteTecnico;
GO

-- 1. Vista de Resumen de Artículos con Promedio de Valoraciones
CREATE OR ALTER VIEW vw_ResumenArticulos AS
SELECT 
    a.ArticuloID,
    a.Titulo,
    c.Nombre AS Categoria,
    a.EstadoActivo,
    a.FechaCreacion,
    ISNULL(AVG(CAST(v.Puntuacion AS FLOAT)), 0) AS PromedioPuntuacion,
    COUNT(v.ValoracionID) AS TotalValoraciones
FROM ArticulosSoporte a
INNER JOIN Categorias c ON a.CategoriaID = c.CategoriaID
LEFT JOIN Valoraciones v ON a.ArticuloID = v.ArticuloID
GROUP BY a.ArticuloID, a.Titulo, c.Nombre, a.EstadoActivo, a.FechaCreacion;
GO

-- 2. Vista de Historial de Consultas
CREATE OR ALTER VIEW vw_HistorialConUsuarios AS
SELECT 
    h.ConsultaID,
    u.Nombre AS Usuario,
    u.Rol,
    h.TextoConsulta,
    h.MetodoBusqueda,
    h.FechaConsulta
FROM HistorialConsultas h
INNER JOIN Usuarios u ON h.UsuarioID = u.UsuarioID;
GO

PRINT 'Vistas creadas correctamente.';
GO
