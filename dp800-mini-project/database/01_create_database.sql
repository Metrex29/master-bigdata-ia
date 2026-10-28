-- ============================================================================
-- SCRIPT 01: Creaciones de la Base de Datos
-- Proyecto: Base de Conocimiento y Sistema de Soporte Técnico Inteligente
-- Certificación: DP-800 - SQL Server 2025
-- ============================================================================

USE master;
GO

IF EXISTS (SELECT name FROM sys.databases WHERE name = N'BD_SoporteTecnico')
BEGIN
    ALTER DATABASE BD_SoporteTecnico SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
    DROP DATABASE BD_SoporteTecnico;
END
GO

CREATE DATABASE BD_SoporteTecnico;
GO

USE BD_SoporteTecnico;
GO

PRINT 'Base de datos BD_SoporteTecnico creada correctamente.';
GO
