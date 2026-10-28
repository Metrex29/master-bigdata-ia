-- ============================================================================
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
