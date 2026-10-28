CREATE DATABASE SoporteInteligenteDB;
GO
USE SoporteInteligenteDB;
GO

-- 1. Tabla de Categorías
CREATE TABLE Categorias (
    CategoriaID INT IDENTITY(1,1) PRIMARY KEY,
    NombreCategoria NVARCHAR(100) NOT NULL UNIQUE,
    NivelCriticidad INT NOT NULL CONSTRAINT CHK_Criticidad CHECK (NivelCriticidad BETWEEN 1 AND 5)
);

-- 2. Tabla de Usuarios de Soporte
CREATE TABLE Usuarios (
    UsuarioID INT IDENTITY(1,1) PRIMARY KEY,
    Nombre NVARCHAR(100) NOT NULL,
    Email NVARCHAR(150) NOT NULL UNIQUE,
    Rol NVARCHAR(50) NOT NULL CONSTRAINT CHK_Rol CHECK (Rol IN ('Admin', 'SoporteN1', 'SoporteN2')),
    FechaRegistro DATETIME2 DEFAULT SYSDATETIME()
);

-- 3. Tabla Principal de Artículos con soporte VECTOR y JSON
CREATE TABLE ArticulosSoporte (
    ArticuloID INT IDENTITY(1,1) PRIMARY KEY,
    CodigoError NVARCHAR(50) NOT NULL,
    Titulo NVARCHAR(255) NOT NULL,
    Sintomas NVARCHAR(MAX) NOT NULL,
    Solucion NVARCHAR(MAX) NOT NULL,
    MetadatosJSON NVARCHAR(MAX) NULL CONSTRAINT CHK_EsJSON CHECK (ISJSON(MetadatosJSON) = 1),
    EsConfidencial BIT NOT NULL DEFAULT 0,
    CategoriaID INT NOT NULL FOREIGN KEY REFERENCES Categorias(CategoriaID),
    AutorID INT NOT NULL FOREIGN KEY REFERENCES Usuarios(UsuarioID),
    FechaCreacion DATETIME2 DEFAULT SYSDATETIME(),
    FechaActualizacion DATETIME2 DEFAULT SYSDATETIME(),
    VectorSintomas VECTOR(384) NULL
);

-- 4. Tabla de Historial de Consultas y Auditoría
CREATE TABLE HistorialConsultas (
    ConsultaID INT IDENTITY(1,1) PRIMARY KEY,
    UsuarioID INT NOT NULL FOREIGN KEY REFERENCES Usuarios(UsuarioID),
    PreguntaUsuario NVARCHAR(MAX) NOT NULL,
    ArticuloRecomendadoID INT NULL FOREIGN KEY REFERENCES ArticulosSoporte(ArticuloID),
    FechaConsulta DATETIME2 DEFAULT SYSDATETIME()
);

-- 5. Tabla de Log de Auditoría para el Trigger
CREATE TABLE LogAuditoriaArticulos (
    LogID INT IDENTITY(1,1) PRIMARY KEY,
    ArticuloID INT NOT NULL,
    Accion NVARCHAR(50) NOT NULL,
    FechaAccion DATETIME2 DEFAULT SYSDATETIME(),
    UsuarioSistema NVARCHAR(100) DEFAULT SUSER_SNAME()
);
GO