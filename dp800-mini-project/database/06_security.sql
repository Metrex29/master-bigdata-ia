-- ============================================================================
-- SCRIPT 06: Seguridad, Roles, Permisos y Dynamic Data Masking (Corregido)
-- ============================================================================

USE BD_SoporteTecnico;
GO

-- 1. Crear Roles de Aplicación
IF NOT EXISTS (SELECT name FROM sys.database_principals WHERE name = 'Rol_Soporte_N1')
    CREATE ROLE Rol_Soporte_N1;

IF NOT EXISTS (SELECT name FROM sys.database_principals WHERE name = 'Rol_Soporte_Admin')
    CREATE ROLE Rol_Soporte_Admin;
GO

-- 2. Asignar Permisos a Roles (Incluye SELECT en Usuarios para probar Data Masking)
GRANT SELECT ON dbo.ArticulosSoporte TO Rol_Soporte_N1;
GRANT SELECT ON dbo.vw_ResumenArticulos TO Rol_Soporte_N1;
GRANT SELECT ON dbo.Usuarios TO Rol_Soporte_N1; -- Permiso concedido para probar enmascaramiento
GRANT EXECUTE ON dbo.sp_RegistrarConsulta TO Rol_Soporte_N1;
DENY DELETE, UPDATE ON dbo.ArticulosSoporte TO Rol_Soporte_N1;

GRANT CONTROL ON DATABASE::BD_SoporteTecnico TO Rol_Soporte_Admin;
GO

-- 3. Crear Usuario de Prueba
IF NOT EXISTS (SELECT name FROM sys.database_principals WHERE name = 'UsuarioNivel1')
    CREATE USER UsuarioNivel1 WITHOUT LOGIN;

-- Asegurar que pertenece al rol
ALTER ROLE Rol_Soporte_N1 ADD MEMBER UsuarioNivel1;
GO

-- 4. Demostración de Dynamic Data Masking (Captura 2)
EXECUTE AS USER = 'UsuarioNivel1';
SELECT UsuarioID, Nombre, Email, Rol FROM Usuarios;
REVERT;
GO

PRINT 'Configuración de seguridad completada correctamente.';
GO
