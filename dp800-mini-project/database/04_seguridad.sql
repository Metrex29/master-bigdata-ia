
USE SoporteInteligenteDB;
GO

-- 1. Dynamic Data Masking (Enmascarar el correo electrónico en la tabla Usuarios)
ALTER TABLE Usuarios
ALTER COLUMN Email ADD MASKED WITH (Function = 'email()');
GO

-- 2. Creación de Usuarios sin Login para pruebas y Roles
CREATE ROLE RolSoporteNivel1;
CREATE ROLE RolAdministrador;

CREATE USER UsuarioTecnicoN1 WITHOUT LOGIN;
CREATE USER UsuarioJefeAdmin WITHOUT LOGIN;

ALTER ROLE RolSoporteNivel1 ADD MEMBER UsuarioTecnicoN1;
ALTER ROLE RolAdministrador ADD MEMBER UsuarioJefeAdmin;

-- Permisos de mínimo privilegio (GRANT / DENY)
GRANT SELECT ON ArticulosSoporte TO RolSoporteNivel1;
GRANT SELECT ON Usuarios TO RolSoporteNivel1;
DENY UPDATE, DELETE, INSERT ON ArticulosSoporte TO RolSoporteNivel1;

GRANT SELECT, INSERT, UPDATE, DELETE ON ArticulosSoporte TO RolAdministrador;
GRANT SELECT ON Usuarios TO RolAdministrador;
GRANT UNMASK TO RolAdministrador;
GO

-- 3. Row-Level Security (RLS) para ocultar artículos confidenciales al Nivel 1
CREATE SCHEMA Security;
GO

CREATE OR ALTER FUNCTION Security.fn_SeguridadArticulos(@EsConfidencial BIT)
RETURNS TABLE
WITH SCHEMABINDING
AS
RETURN SELECT 1 AS PermisoAcceso
WHERE 
    @EsConfidencial = 0 -- Cualquiera puede ver artículos públicos
    OR IS_MEMBER('RolAdministrador') = 1 
    OR IS_MEMBER('db_owner') = 1;
GO

CREATE SECURITY POLICY Security.PoliticaFiltroArticulos
ADD FILTER PREDICATE Security.fn_SeguridadArticulos(EsConfidencial)
ON dbo.ArticulosSoporte
WITH (STATE = ON);
GO


-- cheking
-- Prueba como Técnico de Nivel 1
EXECUTE AS USER = 'UsuarioTecnicoN1';
SELECT ArticuloID, CodigoError, Titulo, EsConfidencial FROM ArticulosSoporte;
SELECT UsuarioID, Nombre, Email, Rol FROM Usuarios;
REVERT;

-- Prueba como Administrador
EXECUTE AS USER = 'UsuarioJefeAdmin';
SELECT ArticuloID, CodigoError, Titulo, EsConfidencial FROM ArticulosSoporte;
SELECT UsuarioID, Nombre, Email, Rol FROM Usuarios;
REVERT;