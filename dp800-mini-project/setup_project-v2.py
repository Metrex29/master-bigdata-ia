# -*- coding: utf-8 -*-
import os

# Se asume que el usuario ya se encuentra dentro del directorio raíz del proyecto (ej. dp800-mini)
BASE_DIR = os.path.abspath(".")

files = {
    "database/01_create_database.sql": """-- ============================================================================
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
""",

    "database/02_create_tables.sql": """-- ============================================================================
-- SCRIPT 02: Creación de Tablas e Integridad Referencial
-- ============================================================================

USE BD_SoporteTecnico;
GO

-- 1. Tabla Categorias
CREATE TABLE Categorias (
    CategoriaID INT IDENTITY(1,1) CONSTRAINT PK_Categorias PRIMARY KEY,
    Nombre NVARCHAR(100) NOT NULL CONSTRAINT UQ_Categorias_Nombre UNIQUE,
    Descripcion NVARCHAR(255) NULL
);

-- 2. Tabla Usuarios
CREATE TABLE Usuarios (
    UsuarioID INT IDENTITY(1,1) CONSTRAINT PK_Usuarios PRIMARY KEY,
    Nombre NVARCHAR(100) NOT NULL,
    Email NVARCHAR(150) MASKED WITH (FUNCTION = 'email()') NOT NULL CONSTRAINT UQ_Usuarios_Email UNIQUE,
    Rol NVARCHAR(50) NOT NULL CONSTRAINT CK_Usuarios_Rol CHECK (Rol IN ('Admin', 'Tecnico_N1', 'Tecnico_N2', 'Usuario')),
    FechaRegistro DATETIME2 DEFAULT SYSDATETIME() NOT NULL
);

-- 3. Tabla ArticulosSoporte
CREATE TABLE ArticulosSoporte (
    ArticuloID INT IDENTITY(1,1) CONSTRAINT PK_ArticulosSoporte PRIMARY KEY,
    Titulo NVARCHAR(200) NOT NULL,
    Contenido NVARCHAR(MAX) NOT NULL,
    CategoriaID INT NOT NULL CONSTRAINT FK_Articulos_Categorias FOREIGN KEY REFERENCES Categorias(CategoriaID),
    EstadoActivo BIT DEFAULT 1 NOT NULL,
    FechaCreacion DATETIME2 DEFAULT SYSDATETIME() NOT NULL,
    FechaActualizacion DATETIME2 DEFAULT SYSDATETIME() NOT NULL,
    EmbeddingContenido VECTOR(768) NULL  -- Tipo VECTOR nativo de SQL Server 2025 (nomic-embed-text)
);

-- 4. Tabla HistorialConsultas
CREATE TABLE HistorialConsultas (
    ConsultaID BIGINT IDENTITY(1,1) CONSTRAINT PK_HistorialConsultas PRIMARY KEY,
    UsuarioID INT NOT NULL CONSTRAINT FK_Historial_Usuarios FOREIGN KEY REFERENCES Usuarios(UsuarioID),
    TextoConsulta NVARCHAR(MAX) NOT NULL,
    FechaConsulta DATETIME2 DEFAULT SYSDATETIME() NOT NULL,
    MetodoBusqueda NVARCHAR(20) NOT NULL CONSTRAINT CK_Historial_Metodo CHECK (MetodoBusqueda IN ('LIKE', 'FullText', 'SemanticVector'))
);

-- 5. Tabla Valoraciones
CREATE TABLE Valoraciones (
    ValoracionID BIGINT IDENTITY(1,1) CONSTRAINT PK_Valoraciones PRIMARY KEY,
    ArticuloID INT NOT NULL CONSTRAINT FK_Valoraciones_Articulos FOREIGN KEY REFERENCES ArticulosSoporte(ArticuloID),
    UsuarioID INT NOT NULL CONSTRAINT FK_Valoraciones_Usuarios FOREIGN KEY REFERENCES Usuarios(UsuarioID),
    Puntuacion INT NOT NULL CONSTRAINT CK_Valoraciones_Puntuacion CHECK (Puntuacion BETWEEN 1 AND 5),
    Comentario NVARCHAR(500) NULL,
    FechaValoracion DATETIME2 DEFAULT SYSDATETIME() NOT NULL
);
GO

PRINT 'Tablas e integridad referencial creadas correctamente.';
GO
""",

    "database/03_insert_data.sql": """-- ============================================================================
-- SCRIPT 03: Carga de Datos de Prueba Realistas
-- ============================================================================

USE BD_SoporteTecnico;
GO

-- Insertar Categorías
INSERT INTO Categorias (Nombre, Descripcion) VALUES
('Autenticación y Permisos', 'Errores de inicio de sesión, permisos denegados y roles de SQL Server'),
('Conectividad y Red', 'Problemas de timeout, puertos bloqueados y configuración ODBC/JDBC'),
('Rendimiento y Recursos', 'Consumo alto de CPU, bloqueos (deadlocks) y cuellos de botella en memoria'),
('Mantenimiento y Backups', 'Estrategias de respaldo, corrupción de bases de datos y shrinking'),
('Desarrollo T-SQL', 'Errores de sintaxis, procedimientos almacenados y optimización de queries');

-- Insertar Usuarios
INSERT INTO Usuarios (Nombre, Email, Rol) VALUES
('Carlos Administrador', 'carlos.admin@empresa.com', 'Admin'),
('Ana Soporte N1', 'ana.soporte@empresa.com', 'Tecnico_N1'),
('Pedro Soporte N2', 'pedro.tecnico@empresa.com', 'Tecnico_N2'),
('Laura Usuario', 'laura.usuario@empresa.com', 'Usuario');

-- Insertar Artículos de Soporte
INSERT INTO ArticulosSoporte (Titulo, Contenido, CategoriaID) VALUES
('Error 229: SELECT permission denied on object', 'El usuario intenta consultar una tabla o vista y recibe el Error 229. Solución: Conceder permisos explícitos mediante GRANT SELECT ON Schema.Tabla TO Usuario o asignar el rol db_datareader.', 1),
('Error 18456: Login failed for user', 'Fallo de autenticación en SQL Server. Puede deberse a contraseña incorrecta, modo de autenticación solo Windows habilitado o usuario deshabilitado. Revisar el Error State en el ERRORLOG.', 1),
('Error de Timeout de Conexión (Execution Timeout Expired)', 'La consulta tardó más del tiempo límite permitido por la aplicación (por defecto 30 segundos). Solución: Reorganizar índices, actualizar estadísticas o ajustar el command timeout en la cadena de conexión.', 2),
('Bloqueos Severos y Deadlocks (Error 1205)', 'Ocurre cuando dos transacciones bloquean recíprocamente los recursos requeridos por la otra. Solución: Capturar el gráfico de deadlock con Extended Events, ordenar el acceso a tablas y mantener transacciones cortas.', 3),
('Consumo excesivo de Memoria RAM por sqlservr.exe', 'SQL Server por diseño reserva la máxima memoria configurada. Para limitar el consumo, ajustar el parámetro max server memory (MB) en sp_configure.', 3),
('Base de datos en estado SUSPECT o RECOVERY PENDING', 'Ocurre por fallo de disco o corrupción del archivo LDF/MDF. Solución: Revisar ERRORLOG, intentar poner en EMERGENCY mode y ejecutar DBCC CHECKDB con REPAIR_ALLOW_DATA_LOSS como último recurso.', 4),
('Error 1105: Could not allocate space for object in database', 'Ocurre cuando el archivo MDF/NDF o el disco físico se queda sin espacio. Solución: Expandir el tamaño del archivo mediante ALTER DATABASE ADD FILE o liberar espacio en el disco.', 4),
('Error 9002: The transaction log for database is full', 'El archivo de registro de transacciones (LDF) está lleno. Causa común: modelo de recuperación FULL sin backups de log periódicos. Solución: Ejecutar BACKUP LOG o cambiar a SIMPLE en entornos de dev.', 4),
('Fallo de conexión SSL/TLS en clientes ODBC 18', 'A partir del driver ODBC 18, Encrypt=Yes es el valor por defecto. Si el servidor usa un certificado autofirmado, se debe especificar TrustServerCertificate=Yes en la cadena de conexión.', 2),
('Imposibilidad de modificar o alterar tablas de producción', 'No me deja consultar o modificar tablas por bloqueos exclusivos (X locks) mantenidos por consultas de larga duración. Usar sp_who2 o sys.dm_exec_requests para identificar la sesión bloqueadora y finalizarla con KILL si es necesario.', 1),
('Uso excesivo de CPU por TempDB Spills', 'Las operaciones de ordenación (SORT) o HASH JOIN no caben en memoria y escriben en TempDB. Solución: Incrementar la asignación de memoria ajustando la estimación de cardinalidad o agregando índices adecuados.', 3),
('Error de Sintaxis en CTEs Recursivas', 'Las CTE recursivas requieren una consulta ancla unida mediante UNION ALL a la consulta recursiva. Omitir UNION ALL genera un error de compilación T-SQL.', 5),
('Configuración de Puertos Estáticos en SQL Server Configuration Manager', 'Si la instancia no responde en el puerto por defecto 1433, verificar si SQL Server Browser está activo o definir un puerto TCP/IP estático en Configuration Manager.', 2),
('Fallo en la ejecución de Jobs de SQL Server Agent', 'El Job falla al iniciar. Verificar el historial del Job (sysjobhistory), asegurarse de que el servicio SQL Server Agent esté en ejecución y revisar los permisos de la cuenta de servicio Proxy.', 4),
('Error 8152: String or binary data would be truncated', 'Se intenta insertar una cadena de texto más larga que la capacidad de la columna objetivo. Solución: Aumentar la longitud del VARCHAR/NVARCHAR o truncar el texto antes de la inserción.', 5),
('Plan de Ejecución Subóptimo por Parameter Sniffing', 'SQL Server reutiliza un plan compilado para el primer parámetro que resulta ineficiente para valores posteriores. Solución: Usar OPTION (RECOMPILE) o OPTION (OPTIMIZE FOR UNKNOWN).', 3),
('Consultas Lentas en Tablas Grandes sin Clustered Index', 'Tablas en formato Heap generan Table Scans masivos. Solución: Definir una Primary Key adecuada que cree automáticamente un Clustered Index.', 3),
('Restablecimiento de Contraseña de sa sin acceso administrativo', 'Si se perdió la contraseña de sa, reiniciar la instancia en modo de usuario único (SQL Server -m) desde CMD y conectar con permisos de administrador local de Windows.', 1),
('Error 2627: Violation of PRIMARY KEY constraint', 'Intento de duplicar un valor clave en una columna con restricción Primary Key o Unique. Solución: Usar MERGE o verificar la existencia previa con IF NOT EXISTS.', 5),
('Uso de JSON en T-SQL: Error de parseo', 'Al procesar documentos JSON con OPENJSON o JSON_VALUE, un formato mal construido genera un fallo. Usar ISJSON() para validar la cadena antes de procesarla.', 5);

-- Cargar datos en Valoraciones
INSERT INTO Valoraciones (ArticuloID, UsuarioID, Puntuacion, Comentario) VALUES
(1, 2, 5, 'Excelente explicación para resolver errores de permisos de lectura.'),
(1, 3, 4, 'Muy claro.'),
(2, 4, 5, 'Resolvió mi problema de Login Failed en minutos.'),
(3, 2, 3, 'Útil pero requirió ajustar también el timeout del cliente.');
GO

PRINT 'Datos de prueba insertados correctamente.';
GO
""",

    "database/04_views.sql": """-- ============================================================================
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
""",

    "database/05_procedures.sql": """-- ============================================================================
-- SCRIPT 05: Procedimientos Almacenados y Consultas Avanzadas T-SQL
-- ============================================================================

USE BD_SoporteTecnico;
GO

-- 1. Stored Procedure para registrar consultas de soporte
CREATE OR ALTER PROCEDURE sp_RegistrarConsulta
    @UsuarioID INT,
    @TextoConsulta NVARCHAR(MAX),
    @MetodoBusqueda NVARCHAR(20)
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO HistorialConsultas (UsuarioID, TextoConsulta, MetodoBusqueda)
    VALUES (@UsuarioID, @TextoConsulta, @MetodoBusqueda);
END;
GO

-- 2. Consulta Avanzada T-SQL: CTE + Window Functions + FOR JSON PATH
CREATE OR ALTER PROCEDURE sp_ObtenerRankingArticulosJSON
AS
BEGIN
    SET NOCOUNT ON;

    WITH RankingArticulos AS (
        SELECT 
            a.ArticuloID,
            a.Titulo,
            c.Nombre AS Categoria,
            ISNULL(AVG(CAST(v.Puntuacion AS FLOAT)), 0) AS PuntuacionPromedio,
            COUNT(v.ValoracionID) AS NumValoraciones,
            DENSE_RANK() OVER (
                PARTITION BY c.CategoriaID 
                ORDER BY ISNULL(AVG(CAST(v.Puntuacion AS FLOAT)), 0) DESC, COUNT(v.ValoracionID) DESC
            ) AS PosicionEnCategoria
        FROM ArticulosSoporte a
        INNER JOIN Categorias c ON a.CategoriaID = c.CategoriaID
        LEFT JOIN Valoraciones v ON a.ArticuloID = v.ArticuloID
        WHERE a.EstadoActivo = 1
        GROUP BY a.ArticuloID, a.Titulo, c.CategoriaID, c.Nombre
    )
    SELECT 
        ArticuloID,
        Titulo,
        Categoria,
        PuntuacionPromedio,
        PosicionEnCategoria
    FROM RankingArticulos
    ORDER BY Categoria, PosicionEnCategoria
    FOR JSON PATH, ROOT('RankingPorCategoria');
END;
GO

PRINT 'Procedimientos almacenados creados correctamente.';
GO
""",

    "database/06_security.sql": """-- ============================================================================
-- SCRIPT 06: Seguridad, Roles, Permisos y Dynamic Data Masking
-- ============================================================================

USE BD_SoporteTecnico;
GO

-- 1. Crear Roles de Aplicación
IF NOT EXISTS (SELECT name FROM sys.database_principals WHERE name = 'Rol_Soporte_N1')
    CREATE ROLE Rol_Soporte_N1;

IF NOT EXISTS (SELECT name FROM sys.database_principals WHERE name = 'Rol_Soporte_Admin')
    CREATE ROLE Rol_Soporte_Admin;
GO

-- 2. Asignar Permisos a Roles
GRANT SELECT ON dbo.ArticulosSoporte TO Rol_Soporte_N1;
GRANT SELECT ON dbo.vw_ResumenArticulos TO Rol_Soporte_N1;
GRANT EXECUTE ON dbo.sp_RegistrarConsulta TO Rol_Soporte_N1;
DENY DELETE, UPDATE ON dbo.ArticulosSoporte TO Rol_Soporte_N1;

GRANT CONTROL ON DATABASE::BD_SoporteTecnico TO Rol_Soporte_Admin;
GO

-- 3. Crear Usuario de Prueba
IF NOT EXISTS (SELECT name FROM sys.database_principals WHERE name = 'UsuarioNivel1')
    CREATE USER UsuarioNivel1 WITHOUT LOGIN;

ALTER ROLE Rol_Soporte_N1 ADD MEMBER UsuarioNivel1;
GO

-- 4. Demostración de Dynamic Data Masking
EXECUTE AS USER = 'UsuarioNivel1';
SELECT UsuarioID, Nombre, Email, Rol FROM Usuarios;
REVERT;
GO

PRINT 'Configuración de seguridad completada correctamente.';
GO
""",

    "database/07_indexes.sql": """-- ============================================================================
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
""",

    "ai/01_create_external_model.sql": """-- ============================================================================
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
    PROVIDER = 'ollama',
    MODEL = 'nomic-embed-text'
);
GO

PRINT 'External Model OllamaEmbeddings creado correctamente en SQL Server 2025.';
GO
""",

    "ai/02_generate_embeddings.sql": """-- ============================================================================
-- SCRIPT AI 02: Generación y Almacenamiento Vectorial de Embeddings
-- ============================================================================

USE BD_SoporteTecnico;
GO

PRINT 'Iniciando generación de embeddings con AI_GENERATE_EMBEDDINGS...';

UPDATE ArticulosSoporte
SET EmbeddingContenido = AI_GENERATE_EMBEDDINGS(Contenido, OllamaEmbeddings)
WHERE EstadoActivo = 1;
GO

-- Verificación de la columna vectorial
SELECT 
    ArticuloID, 
    Titulo, 
    EmbeddingContenido
FROM ArticulosSoporte;
GO

PRINT 'Embeddings vectoriales generados y almacenados con éxito.';
GO
""",

    "ai/03_vector_search.sql": """-- ============================================================================
-- SCRIPT AI 03: Motor de Búsqueda Semántica Vectorial (Nivel 2)
-- ============================================================================

USE BD_SoporteTecnico;
GO

-- 1. Crear Stored Procedure de Búsqueda Semántica con Distancia Coseno
CREATE OR ALTER PROCEDURE sp_BuscarSoporteSemantico
    @TextoConsulta NVARCHAR(MAX),
    @TopK INT = 5
AS
BEGIN
    SET NOCOUNT ON;

    -- Generar el vector embedding de la consulta del usuario al vuelo
    DECLARE @QueryVector VECTOR(768);
    SET @QueryVector = AI_GENERATE_EMBEDDINGS(@TextoConsulta, OllamaEmbeddings);

    -- Ejecutar Vector Search utilizando VECTOR_DISTANCE con similitud Coseno
    SELECT TOP (@TopK)
        a.ArticuloID,
        a.Titulo,
        c.Nombre AS Categoria,
        a.Contenido,
        CAST((1.0 - VECTOR_DISTANCE('cosine', a.EmbeddingContenido, @QueryVector)) * 100 AS DECIMAL(5,2)) AS PorcentajeSimilitud
    FROM ArticulosSoporte a
    INNER JOIN Categorias c ON a.CategoriaID = c.CategoriaID
    WHERE a.EstadoActivo = 1 AND a.EmbeddingContenido IS NOT NULL
    ORDER BY VECTOR_DISTANCE('cosine', a.EmbeddingContenido, @QueryVector) ASC;
END;
GO

-- 2. DEMOSTRACIÓN COMPARATIVA PARA LA PRESENTACIÓN Y DEMO EN DIRECTO
PRINT '====================================================================';
PRINT 'DEMO 1: BÚSQUEDA TRADICIONAL CON LIKE (Devuelve 0 resultados)';
PRINT '====================================================================';
SELECT ArticuloID, Titulo, Contenido 
FROM ArticulosSoporte 
WHERE Contenido LIKE '%no me deja consultar tablas%';
GO

PRINT '====================================================================';
PRINT 'DEMO 2: BÚSQUEDA SEMÁNTICA VECTORIAL CON IA (Devuelve el ranking conceptual)';
PRINT '====================================================================';
EXEC sp_BuscarSoporteSemantico @TextoConsulta = N'no me deja consultar tablas', @TopK = 5;
GO
""",

    "src/app.py": """import os
import streamlit as st
import pandas as pd
import pyodbc
from dotenv import load_dotenv

load_dotenv()

DB_SERVER = os.getenv("DB_SERVER", "localhost")
DB_NAME = os.getenv("DB_NAME", "BD_SoporteTecnico")

st.set_page_config(
    page_title="Soporte Técnico Inteligente - SQL Server 2025",
    page_icon="🔍",
    layout="wide"
)

st.title("🔍 Sistema de Soporte Técnico Inteligente")
st.caption("Búsqueda Semántica Vectorial impulsada por SQL Server 2025 + Ollama")

def get_db_connection():
    conn_str = (
        f"DRIVER={{ODBC Driver 18 for SQL Server}};"
        f"SERVER={DB_SERVER};"
        f"DATABASE={DB_NAME};"
        f"Trusted_Connection=yes;"
        f"TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str)

col1, col2 = st.columns()
with col1:
    user_query = st.text_input(
        "Describe tu problema técnico en lenguaje natural:",
        placeholder="Ej: no me deja consultar tablas, error de timeout, base de datos llena..."
    )
with col2:
    st.write("")
    st.write("")
    search_button = st.button("Buscar Solución", type="primary", use_container_width=True)

if search_button and user_query:
    with st.spinner("Buscando artículos relevantes en SQL Server 2025..."):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            query = "{CALL sp_BuscarSoporteSemantico (?, ?)}"
            cursor.execute(query, (user_query, 5))
            rows = cursor.fetchall()
            
            if rows:
                st.subheader("📋 Artículos Más Relevantes Encontrados")
                for row in rows:
                    articulo_id, titulo, categoria, contenido, score = row
                    with st.expander(f"📌 {titulo} — **Similitud: {score}%**"):
                        st.markdown(f"**Categoría:** `{categoria}`")
                        st.write(contenido)
                        st.progress(float(score) / 100.0)
            else:
                st.warning("No se encontraron artículos relevantes.")
            
            conn.close()
        except Exception as e:
            st.error(f"Error al conectar con SQL Server 2025: {str(e)}")
            st.info("Asegúrate de que SQL Server esté en ejecución y ODBC Driver 18 esté instalado.")
""",

    ".env.example": """DB_SERVER=localhost
DB_NAME=BD_SoporteTecnico
""",

    ".gitignore": """# Entorno virtual y secretos
.env
venv/
__pycache__/
*.pyc

# IDEs
.vscode/
.idea/

# Archivos de SSMS y temporales
*.user
*.suo
""",

    "requirements.txt": """streamlit>=1.30.0
pyodbc>=5.0.0
python-dotenv>=1.0.0
pandas>=2.0.0
"""
}

# Leer proceso.md si existe en la ubicación previa o crearlo
proceso_path = "/workspace/artifacts/proceso.md"
if os.path.exists(proceso_path):
    with open(proceso_path, "r", encoding="utf-8") as f:
        files["docs/proceso.md"] = f.read()

def main():
    print(f"Creando archivos y carpetas directamente en: {BASE_DIR}")
    for rel_path, content in files.items():
        full_path = os.path.join(BASE_DIR, rel_path)
        folder = os.path.dirname(full_path)
        if folder and not os.path.exists(folder):
            os.makedirs(folder, exist_ok=True)
            print(f"Carpetas creadas: {folder}")
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Creado: {rel_path}")
    print("\n¡Proyecto generado exitosamente directamente en la carpeta actual!")

if __name__ == "__main__":
    main()
