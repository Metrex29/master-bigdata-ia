# 🧗🏽‍♂️ Practica 09 - Mini-proyecto BD Vectoriales (Nivel 3)

## Desarrollo de una solución inteligente con SQL Server 2025

**Certificación:** Microsoft DP-800: SQL AI Developer Associate  
**Entorno de Ejecución:** SQL Server 2025 (Local) + SSMS + Ollama  
**Nivel Implementado:** Nivel 3 (SQL Server 2025 + Diseño BD + T-SQL + Seguridad/Optimización + Embeddings + Vector Search + RAG + Modelo Local)

---

# 1. Contexto, Problema y Arquitectura

## Caso de Estudio
El proyecto aborda el diseño e implementación de una **Base de Conocimiento y Sistema de Soporte Técnico Inteligente** para una organización, desarrollado íntegramente sobre **SQL Server 2025** en un entorno local. El sistema centraliza artículos de resolución de incidencias, errores comunes de infraestructura, guías de configuración y auditoría de soporte.

## Problema a Resolver
En los sistemas de soporte tradicionales, las búsquedas se basan en coincidencias exactas (`LIKE`), lo que falla cuando el usuario describe el síntoma en lenguaje natural sin conocer el código de error técnico (ej. buscar *"no me deja consultar tablas"* en lugar de *"Error 229: SELECT permission denied"*). Con **Vector Search** y **RAG**, el sistema comprende la intención semántica y redacta una respuesta precisa basada exclusivamente en la documentación oficial de la empresa.

## Diferencia entre LLM y RAG
* **LLM estándar:** Responde de memoria con su entrenamiento general, pudiendo inventar datos (*alucinaciones*) y desconociendo las normativas o configuraciones internas de nuestra empresa.
* **RAG (SQL Server + Vector Search + Contexto + LLM):** Primero busca en SQL Server los artículos internos más similares mediante vectores, construye un contexto cerrado y obliga al LLM local a responder **únicamente** con esa información validada.

## Diagrama de Arquitectura

```text
                    ┌───────────────────┐
                    │      Usuario      │
                    └─────────┬─────────┘
                              │ 1. Pregunta en lenguaje natural
                              ▼
                 ┌─────────────────────────┐
                 │    SQL Server 2025      │
                 │                         │
                 │ Tablas + Triggers + Vistas│
                 │ AI_GENERATE_EMBEDDINGS  │
                 │ Vector Search (Similitud)│
                 │ Construcción Contexto   │
                 └───────────┬─────────────┘
                             │ 2. Prompt + Contexto recuperado
                             ▼
                    ┌──────────────────┐
                    │   Modelo Local   │
                    │  Ollama (Phi-3 / │
                    │   all-minilm)    │
                    └───────────┬──────┘
                                │ 3. Respuesta generada (RAG)
                                ▼
                           SQL Server
```

---

# 2. Prerrequisitos y Preparación de Modelos Locales (Ollama)

Descargamos e instalamos los dos modelos locales necesarios en PowerShell: `all-minilm` (para generar embeddings de 384 dimensiones) y `phi3` (LLM generativo para el bloque RAG):

```powershell
ollama pull all-minilm
ollama pull phi3
ollama list
```
![listado de las descargas ollama](image.png)
Comprobamos en la terminal que ambos modelos están descargados y activos en local:



---

# 3. Diseño y Desarrollo de la Base de Datos (BLOQUE A)

## 3.1. Creación de la Base de Datos y Tablas Relacionales
Creamos la base de datos `SoporteInteligenteDB` con sus tablas normalizadas, `PRIMARY KEY`, `FOREIGN KEY`, `CONSTRAINTS`, metadatos en `JSON` y el tipo de datos nativo `VECTOR(384)`:

```sql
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
```
![creacion de las tablas y bd](image-1.png)
Comprobamos que la base de datos y las tablas se han creado correctamente en el Object Explorer de SSMS:



## 3.2. Objetos de Programación (Views, Stored Procedures, Functions y Triggers)

Implementamos una vista, una función escalar, un procedimiento almacenado y un disparador (trigger) de auditoría:

```sql
USE SoporteInteligenteDB;
GO

-- 1. VIEW: Vista consolidada de artículos y sus categorías
CREATE OR ALTER VIEW vw_ResumenArticulos AS
SELECT 
    a.ArticuloID,
    a.CodigoError,
    a.Titulo,
    c.NombreCategoria,
    c.NivelCriticidad,
    u.Nombre AS Autor,
    a.EsConfidencial,
    JSON_VALUE(a.MetadatosJSON, '$.entorno') AS EntornoSistema
FROM ArticulosSoporte a
INNER JOIN Categorias c ON a.CategoriaID = c.CategoriaID
INNER JOIN Usuarios u ON a.AutorID = u.UsuarioID;
GO

-- 2. FUNCTION: Función que calcula el total de artículos por categoría
CREATE OR ALTER FUNCTION fn_ContarArticulosPorCategoria (@CategoriaID INT)
RETURNS INT
AS
BEGIN
    DECLARE @Total INT;
    SELECT @Total = COUNT(*) FROM ArticulosSoporte WHERE CategoriaID = @CategoriaID;
    RETURN ISNULL(@Total, 0);
END;
GO

-- 3. STORED PROCEDURE: Procedimiento para insertar nuevos artículos de soporte
CREATE OR ALTER PROCEDURE sp_InsertarArticulo
    @CodigoError NVARCHAR(50),
    @Titulo NVARCHAR(255),
    @Sintomas NVARCHAR(MAX),
    @Solucion NVARCHAR(MAX),
    @MetadatosJSON NVARCHAR(MAX),
    @EsConfidencial BIT,
    @CategoriaID INT,
    @AutorID INT
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO ArticulosSoporte (CodigoError, Titulo, Sintomas, Solucion, MetadatosJSON, EsConfidencial, CategoriaID, AutorID)
    VALUES (@CodigoError, @Titulo, @Sintomas, @Solucion, @MetadatosJSON, @EsConfidencial, @CategoriaID, @AutorID);
END;
GO

-- 4. TRIGGER: Disparador para auditar modificaciones o inserciones en artículos
CREATE OR ALTER TRIGGER trg_AuditarArticulos
ON ArticulosSoporte
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    INSERT INTO LogAuditoriaArticulos (ArticuloID, Accion)
    SELECT i.ArticuloID, 
           CASE WHEN EXISTS(SELECT 1 FROM deleted) THEN 'UPDATE' ELSE 'INSERT' END
    FROM inserted i;
END;
GO
```
![creacion de vistas triggers, etc](image-2.png)
Comprobamos la creación de los objetos de programación en SSMS:



---

# 4. Desarrollo SQL Asistido por IA e Inserción de Datos (BLOQUE B)

Utilizamos una herramienta de IA generativa (gemini) para generar datos de prueba realistas y consultas analíticas avanzadas.

* **Prompt utilizado:** *"Genera un script T-SQL para SQL Server 2025 que inserte 4 categorías, 3 usuarios y 8 artículos de soporte técnico sobre errores reales de SQL Server, redes y permisos, incluyendo un campo JSON con entorno y versión. Añade una consulta avanzada que use CTE, Window Functions (ROW_NUMBER) y extracción de JSON."*
* **Partes aceptadas:** La estructura de los `INSERT` y el uso de `ROW_NUMBER() OVER (PARTITION BY...)`.
* **Partes corregidas:** Se ajustaron los valores de la columna `Rol` y `NivelCriticidad` para que cumplieran con las restricciones `CHECK` definidas en nuestro esquema (`CHK_Rol` y `CHK_Criticidad`).
* **Verificación:** Se ejecutó el lote en SSMS verificando que el trigger poblará automáticamente la tabla `LogAuditoriaArticulos`.

## 4.1. Inserción de Datos de Prueba

```sql
USE SoporteInteligenteDB;
GO

INSERT INTO Categorias (NombreCategoria, NivelCriticidad) VALUES
('Motor de Base de Datos y Permisos', 4),
('Conectividad y Redes', 5),
('Rendimiento y Memoria', 3),
('Seguridad e Infraestructura Confidencial', 5);

INSERT INTO Usuarios (Nombre, Email, Rol) VALUES
('Carlos Admin', 'carlos.admin@empresa.local', 'Admin'),
('Laura Soporte', 'laura.n1@empresa.local', 'SoporteN1'),
('Miguel Especialista', 'miguel.n2@empresa.local', 'SoporteN2');

INSERT INTO ArticulosSoporte (CodigoError, Titulo, Sintomas, Solucion, MetadatosJSON, EsConfidencial, CategoriaID, AutorID) VALUES
('ERR-18456', 'Fallo de inicio de sesión del usuario en SQL Server', 
 'El usuario intenta conectarse al servidor pero recibe un mensaje indicando que ha fallado el inicio de sesión o no tiene acceso a la instancia.', 
 'Verificar en las propiedades del servidor que la autenticación esté en Modo Mixto (SQL Server y Windows), comprobar que el login esté habilitado y que la base de datos por defecto sea accesible.', 
 '{"entorno": "Produccion", "version": "SQL 2025", "prioridad": "Alta"}', 0, 2, 1),

('ERR-229', 'Permiso SELECT denegado en el objeto o tabla', 
 'No me deja consultar tablas de ventas ni hacer lecturas sobre las vistas del esquema principal. Aparece acceso denegado al intentar leer datos.', 
 'Ejecutar el comando GRANT SELECT ON OBJECT::Esquema.NombreTabla TO NombreUsuario o añadir al usuario al rol db_datareader.', 
 '{"entorno": "Produccion", "version": "SQL 2025", "prioridad": "Media"}', 0, 1, 1),

('ERR-1205', 'Víctima de interbloqueo (Deadlock) en transacciones', 
 'Las consultas se quedan colgadas y de repente se cancela el proceso indicando que la transacción fue elegida como víctima de un bloqueo mutuo.', 
 'Revisar el grafo de interbloqueo en Extended Events, asegurar que las tablas se actualizan en el mismo orden en todos los procedimientos y crear índices de cobertura para reducir el tiempo de bloqueo.', 
 '{"entorno": "Produccion", "version": "SQL 2025", "prioridad": "Alta"}', 0, 3, 3),

('ERR-53', 'Error de red o instancia no encontrada al conectar a SQL Server', 
 'No se puede abrir la conexión con la base de datos, el servidor no responde o dice que el host remoto no existe en la red.', 
 'Abrir SQL Server Configuration Manager, habilitar el protocolo TCP/IP, verificar que el servicio SQL Server esté en ejecución y abrir el puerto 1433 en el firewall de Windows.', 
 '{"entorno": "Desarrollo", "version": "SQL 2025", "prioridad": "Critica"}', 0, 2, 2),

('ERR-9002', 'El registro de transacciones de la base de datos está lleno', 
 'El sistema no permite insertar ni actualizar registros nuevos porque dice que el archivo log se ha quedado sin espacio libre en el disco.', 
 'Realizar un backup del log de transacciones inmediatamente si está en modo FULL, o ampliar el tamaño máximo del archivo .ldf y revisar si hay transacciones abiertas huérfanas con DBCC OPENTRAN.', 
 '{"entorno": "Produccion", "version": "SQL 2025", "prioridad": "Critica"}', 0, 3, 3),

('SEC-001', 'Rotación de certificados TDE y claves maestras del servidor', 
 'Procedimiento interno confidencial para recuperar la clave maestra de cifrado transparente de datos ante una brecha de seguridad.', 
 'Ejecutar ALTER MASTER KEY REGENERATE y restaurar el certificado desde el almacén seguro de claves local usando la cuenta de administración de dominio.', 
 '{"entorno": "Seguridad", "version": "SQL 2025", "prioridad": "Critica"}', 1, 4, 1);
GO
```

Comprobamos que los datos se han insertado y que el Trigger de auditoría ha registrado las inserciones:
![alt text](image-3.png)


## 4.2. Consulta T-SQL Avanzada (CTE + Window Functions + JSON)

Ejecutamos la consulta avanzada combinando Expresiones de Tabla Común (`CTE`), funciones de ventana (`ROW_NUMBER`, `COUNT OVER`) y extracción de propiedades `JSON`:

```sql
WITH CTE_AnalisisArticulos AS (
    SELECT 
        a.ArticuloID,
        a.CodigoError,
        a.Titulo,
        c.NombreCategoria,
        c.NivelCriticidad,
        JSON_VALUE(a.MetadatosJSON, '$.entorno') AS Entorno,
        JSON_VALUE(a.MetadatosJSON, '$.prioridad') AS PrioridadJSON,
        ROW_NUMBER() OVER (PARTITION BY a.CategoriaID ORDER BY a.FechaCreacion DESC) AS RankingEnCategoria,
        COUNT(*) OVER (PARTITION BY a.CategoriaID) AS TotalEnCategoria
    FROM ArticulosSoporte a
    INNER JOIN Categorias c ON a.CategoriaID = c.CategoriaID
)
SELECT 
    CodigoError,
    Titulo,
    NombreCategoria,
    Entorno,
    PrioridadJSON,
    RankingEnCategoria,
    TotalEnCategoria
FROM CTE_AnalisisArticulos
ORDER BY NivelCriticidad DESC, RankingEnCategoria ASC;
```

Resultado de la consulta T-SQL avanzada:

![alt text](image-4.png)

---

# 5. Seguridad de SQL Server (BLOQUE C)

Implementamos tres mecanismos de seguridad: **Roles y Principio de Mínimo Privilegio (`GRANT`/`DENY`)**, **Dynamic Data Masking (DDM)** sobre el email de los usuarios y **Row-Level Security (RLS)** para que los técnicos de Nivel 1 no puedan ver artículos marcados como confidenciales (`EsConfidencial = 1`):

```sql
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
```
![alt text](image-5.png)
Demostramos el funcionamiento ejecutando consultas como `UsuarioTecnicoN1` (ve correos enmascarados y **no** ve el artículo confidencial `SEC-001`) frente a `UsuarioJefeAdmin` (ve todos los registros y los correos sin máscara):

```sql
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
```

Comprobación de seguridad (diferencia de resultados entre ambos usuarios):
![alt text](image-6.png)


---

# 6. Optimización de Consultas (BLOQUE D)

## 6.1. Estado Inicial (Antes de optimizar)
Activamos las estadísticas de lectura (`STATISTICS IO, TIME`) y el **Actual Execution Plan** (`Ctrl + M` en SSMS) para evaluar una consulta que filtra por `CategoriaID` y `CodigoError`:

```sql
SET STATISTICS IO ON;
SET STATISTICS TIME ON;

SELECT ArticuloID, CodigoError, Titulo, FechaCreacion
FROM ArticulosSoporte
WHERE CategoriaID = 2 AND CodigoError = 'ERR-18456';
```



## 6.2. Aplicación de la Mejora (Índice Compuesto con INCLUDE)
Creamos un índice no agrupado compuesto sobre las columnas de búsqueda (`CategoriaID`, `CodigoError`) e incluimos (`INCLUDE`) las columnas proyectadas para lograr un *Index Seek* puro sin necesidad de hacer *Key Lookup*:

```sql
CREATE NONCLUSTERED INDEX IX_ArticulosSoporte_Categoria_Codigo
ON ArticulosSoporte (CategoriaID, CodigoError)
INCLUDE (Titulo, FechaCreacion);
GO
```

## 6.3. Resultado Final (Después de optimizar)
Volvemos a ejecutar exactamente la misma consulta y analizamos el nuevo plan de ejecución:

```sql
SELECT ArticuloID, CodigoError, Titulo, FechaCreacion
FROM ArticulosSoporte
WHERE CategoriaID = 2 AND CodigoError = 'ERR-18456';

SET STATISTICS IO OFF;
SET STATISTICS TIME OFF;
```

Capturamos el nuevo Execution Plan donde se evidencia el cambio a **Index Seek** y el menor coste de ejecución:

![alt text](image-7.png)

---

# 7. Modelos y Embeddings en SQL Server 2025 (BLOQUE E)

* **Modelo utilizado:** `all-minilm` ejecutándose localmente en Ollama (`http://localhost:11434`).
* **Columnas vectorizadas:** Concatenación de `Titulo` y `Sintomas` para dotar al vector de todo el contexto descriptivo del fallo.
* **Dimensión del vector:** `VECTOR(384)`, que coincide con la salida nativa del modelo `all-minilm`.

## 7.1. Habilitar Endpoints REST y registrar el Modelo Externo
Habilitamos la invocación de endpoints externos en SQL Server 2025 y registramos el modelo local:

```sql
USE master;
GO
EXEC sp_configure 'show advanced options', 1;
RECONFIGURE;
GO
EXEC sp_configure 'external rest endpoint enabled', 1;
RECONFIGURE;
GO

USE SoporteInteligenteDB;
GO

-- Registro del modelo externo apuntando al servidor local de Ollama
CREATE EXTERNAL MODEL Ollama_MiniLM
WITH (
    LOCATION = 'http://localhost:11434/api/embeddings',
    API_FORMAT = 'Ollama',
    MODEL_TYPE = EMBEDDINGS,
    MODEL = 'all-minilm'USE master;
GO
EXEC sp_configure 'show advanced options', 1;
RECONFIGURE;
GO
EXEC sp_configure 'external rest endpoint enabled', 1;
RECONFIGURE;
GO

USE SoporteInteligenteDB;
GO

-- 0. Borramos el modelo si ya existía para evitar errores
DROP EXTERNAL MODEL IF EXISTS Ollama_MiniLM;
GO

-- 1. Registro del modelo externo apuntando al servidor local de Ollama
CREATE EXTERNAL MODEL Ollama_MiniLM
WITH (
    LOCATION = 'http://localhost:11434/api/embeddings',
    API_FORMAT = 'Ollama',
    MODEL_TYPE = EMBEDDINGS,
    MODEL = 'all-minilm'
);
GO

-- 2. Generar y guardar los vectores (Embeddings)
UPDATE ArticulosSoporte
SET VectorSintomas = AI_GENERATE_EMBEDDINGS(
    CONCAT(Titulo, '. ', Sintomas) USE MODEL Ollama_MiniLM
)
WHERE VectorSintomas IS NULL;
GO

-- 3. Comprobación visual de los vectores
SELECT 
    ArticuloID, 
    CodigoError, 
    Titulo, 
    CAST(VectorSintomas AS NVARCHAR(MAX)) AS MuestraVector
FROM ArticulosSoporte;
GO
);
GO
```

*(Nota: Si en la build local de SQL Server 2025 el servicio corre bajo una cuenta sin acceso directo a `CREATE EXTERNAL MODEL` sin HTTPS, también podemos poblar la columna `VECTOR(384)` invocando directamente el endpoint local de Ollama con `sp_invoke_external_rest_endpoint` mediante una función auxiliar).*

## 7.2. Generación y Almacenamiento de Embeddings
Generamos los vectores de 384 dimensiones para todos los artículos de nuestra tabla `ArticulosSoporte`:

```sql
-- Opción A: Usando AI_GENERATE_EMBEDDINGS nativo
UPDATE ArticulosSoporte
SET VectorSintomas = AI_GENERATE_EMBEDDINGS(CONCAT(Titulo, ': ', Sintomas) USE MODEL Ollama_MiniLM)
WHERE VectorSintomas IS NULL;
GO
```

*(Alternativa directa por API REST local a Ollama en caso de usar HTTP sin certificado TLS en local)*:
```sql
CREATE OR ALTER PROCEDURE sp_GenerarEmbeddingOllama
    @Texto NVARCHAR(MAX),
    @VectorSalida VECTOR(384) OUTPUT
AS
BEGIN
    DECLARE @Payload NVARCHAR(MAX) = JSON_MODIFY(JSON_MODIFY('{}', '$.model', 'all-minilm'), '$.prompt', @Texto);
    DECLARE @Response NVARCHAR(MAX);

    EXEC sp_invoke_external_rest_endpoint
        @url = N'http://localhost:11434/api/embeddings',
        @method = 'POST',
        @payload = @Payload,
        @response = @Response OUTPUT;

    DECLARE @JsonArray NVARCHAR(MAX) = JSON_QUERY(@Response, '$.result.embedding');
    SET @VectorSalida = CAST(@JsonArray AS VECTOR(384));
END;
GO

-- Poblar los vectores de todos los artículos
DECLARE @ID INT, @TextoArticulo NVARCHAR(MAX), @Vec VECTOR(384);
DECLARE cur CURSOR FOR SELECT ArticuloID, CONCAT(Titulo, '. ', Sintomas) FROM ArticulosSoporte;
OPEN cur;
FETCH NEXT FROM cur INTO @ID, @TextoArticulo;
WHILE @@FETCH_STATUS = 0
BEGIN
    EXEC sp_GenerarEmbeddingOllama @Texto = @TextoArticulo, @VectorSalida = @Vec OUTPUT;
    UPDATE ArticulosSoporte SET VectorSintomas = @Vec WHERE ArticuloID = @ID;
    FETCH NEXT FROM cur INTO @ID, @TextoArticulo;
END;
CLOSE cur;
DEALLOCATE cur;
GO
```

Comprobamos que la columna `VectorSintomas` de tipo `VECTOR(384)` se ha rellenado con las representaciones matemáticas:

```sql
SELECT ArticuloID, CodigoError, Titulo, CAST(VectorSintomas AS NVARCHAR(MAX)) AS MuestraVector
FROM ArticulosSoporte;
```



---

# 8. Intelligent Search / Vector Search (BLOQUE F)

Construimos nuestro motor de búsqueda semántica usando la función `VECTOR_DISTANCE` con la métrica **distancia coseno (`cosine`)**, ya que mide el ángulo semántico entre vectores independientemente de la longitud del texto.

El usuario busca en lenguaje coloquial: *"no me deja consultar tablas de ventas"* (observa que no menciona la palabra `SELECT` ni el código `ERR-229`).

```sql
USE SoporteInteligenteDB;
GO

DECLARE @ConsultaUsuario NVARCHAR(MAX) = N'no me deja consultar tablas de ventas';
DECLARE @VectorBusqueda VECTOR(384);

-- Generamos el embedding de la pregunta del usuario en tiempo real
EXEC sp_GenerarEmbeddingOllama @Texto = @ConsultaUsuario, @VectorSalida = @VectorBusqueda OUTPUT;

-- Búsqueda Vectorial ordenada por menor distancia coseno (mayor similitud)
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
```

Comprobamos cómo SQL Server 2025 devuelve en el **TOP 1** el artículo `ERR-229` (Permiso SELECT denegado) gracias a la similitud conceptual:



---

# 9. RAG — Retrieval-Augmented Generation (BLOQUE G - Nivel 3)

Implementamos el flujo completo de **RAG** dentro de SQL Server 2025:
1. El usuario realiza una pregunta técnica: *"¿Cómo puedo solucionar el error de conexión 18456 al entrar al servidor?"*
2. Convertimos la pregunta en un `VECTOR(384)`.
3. Recuperamos los documentos más relevantes de `ArticulosSoporte` usando `VECTOR_DISTANCE`.
4. Construimos el prompt inyectando el contexto recuperado.
5. Invocamos al LLM local (`phi3` en Ollama) desde T-SQL y mostramos los 4 elementos exigidos en la rúbrica.

```sql
USE SoporteInteligenteDB;
GO

CREATE OR ALTER PROCEDURE sp_AsistenteSoporteRAG
    @Pregunta NVARCHAR(MAX)
AS
BEGIN
    SET NOCOUNT ON;

    -- 1. Convertir la pregunta del usuario en Vector
    DECLARE @VectorPregunta VECTOR(384);
    EXEC sp_GenerarEmbeddingOllama @Texto = @Pregunta, @VectorSalida = @VectorPregunta OUTPUT;

    -- 2. Recuperar los 2 documentos más relevantes mediante Vector Search
    DECLARE @DocumentosRecuperados NVARCHAR(MAX) = N'';
    
    SELECT TOP 2
        @DocumentosRecuperados = @DocumentosRecuperados + 
        N'[' + CodigoError + N' - ' + Titulo + N']: Síntomas: ' + Sintomas + N' | Solución Oficial: ' + Solucion + CHAR(13) + CHAR(10)
    FROM ArticulosSoporte
    ORDER BY VECTOR_DISTANCE('cosine', @VectorPregunta, VectorSintomas) ASC;

    -- 3. Construir el Contexto y el Prompt para el LLM
    DECLARE @PromptRAG NVARCHAR(MAX) = 
        N'Eres un asistente experto de soporte técnico de TI. Responde en español a la pregunta del usuario basándote ÚNICAMENTE en la siguiente documentación oficial recuperada de SQL Server. Sé claro y da los pasos de solución.' + CHAR(13) + CHAR(10) +
        N'--- DOCUMENTACIÓN RECUPERADA ---' + CHAR(13) + CHAR(10) +
        @DocumentosRecuperados + CHAR(13) + CHAR(10) +
        N'--- PREGUNTA DEL USUARIO ---' + CHAR(13) + CHAR(10) +
        @Pregunta;

    -- 4. Invocar al LLM local (Phi-3 en Ollama)
    DECLARE @PayloadLLM NVARCHAR(MAX) = JSON_MODIFY(
        JSON_MODIFY(
            JSON_MODIFY('{}', '$.model', 'phi3'),
            '$.prompt', @PromptRAG
        ),
        '$.stream', CAST(0 AS BIT)
    );

    DECLARE @RespuestaJSON NVARCHAR(MAX);

    EXEC sp_invoke_external_rest_endpoint
        @url = N'http://localhost:11434/api/generate',
        @method = 'POST',
        @payload = @PayloadLLM,
        @timeout = 120,
        @response = @RespuestaJSON OUTPUT;

    -- 5. Devolver claramente los 4 elementos requeridos en el Bloque G
    SELECT 
        @Pregunta AS [1_Pregunta_Usuario],
        @DocumentosRecuperados AS [2_Documentos_Recuperados_SQL],
        @PromptRAG AS [3_Contexto_Enviado_Al_Modelo],
        JSON_VALUE(@RespuestaJSON, '$.result.response') AS [4_Respuesta_Final_LLM_RAG];
END;
GO

-- Ejecutamos la prueba del sistema RAG
EXEC sp_AsistenteSoporteRAG 
    @Pregunta = N'¿Cómo puedo solucionar el error de conexión 18456 al intentar entrar a SQL Server?';
GO
```

Capturamos la ejecución del procedimiento RAG mostrando la pregunta, los artículos recuperados por búsqueda vectorial, el contexto construido y la respuesta final redactada por el LLM local:



---

# 10. Estructura del Repositorio GitHub e Instalación

## Estructura de Carpetas del Proyecto
```text
dp800-mini-project/
│
├── README.md
├── docs/
│   ├── arquitectura.png
│   ├── proyecto.md
│   └── proyecto.pdf
├── database/
│   ├── 01_create_database.sql
│   ├── 02_create_tables.sql
│   ├── 03_insert_data.sql
│   ├── 04_views_functions_triggers.sql
│   ├── 05_procedures_avanzadas.sql
│   ├── 06_security.sql
│   └── 07_indexes_optimization.sql
├── ai/
│   ├── 08_create_external_model.sql
│   ├── 09_generate_embeddings.sql
│   ├── 10_vector_search.sql
│   └── 11_rag_pipeline.sql
├── tests/
│   └── tests_validacion.sql
├── presentation/
│   └── dp800-project.pptx
└── .gitignore
```

## Guía Paso a Paso de Reproducción
1. Clonar el repositorio en Windows 11 con SQL Server 2025 y SSMS instalados.
2. Instalar Ollama y descargar los modelos ejecutando en terminal: `ollama pull all-minilm` y `ollama pull phi3`.
3. Ejecutar en orden los scripts de la carpeta `/database` (`01` al `07`).
4. Ejecutar los scripts de la carpeta `/ai` (`08` al `11`) para habilitar endpoints locales, vectorizar la tabla y lanzar las consultas de Vector Search y RAG.

## Checklist de Funcionalidades DP-800 Implementadas
```text
✓ Diseño de base de datos relacional (PK, FK, Constraints, JSON, VECTOR)
✓ Objetos de programación (Views, Stored Procedures, Functions, Triggers)
✓ Consultas avanzadas T-SQL (CTE, Window Functions, JSON)
✓ Desarrollo SQL asistido por IA documentado y verificado
✓ Seguridad (Roles, GRANT/DENY, Dynamic Data Masking y Row-Level Security)
✓ Optimización de consultas (Análisis de Execution Plan, Logical Reads e Index Seek)
✓ Generación y almacenamiento de Embeddings locales (all-minilm -> VECTOR(384))
✓ Intelligent Search / Vector Search con métrica de distancia coseno
✓ Solución completa RAG en local integrando SQL Server 2025 + Ollama (Phi-3)
```

---

# 11. Conclusiones

* **Qué se ha aprendido:** Se ha comprendido de forma práctica cómo SQL Server 2025 integra el tipo de datos `VECTOR` y funciones de distancia semántica dentro del propio motor transaccional, permitiendo construir arquitecturas RAG sin depender de bases de datos vectoriales externas y manteniendo toda la seguridad (RLS, DDM) en el mismo lugar.
* **Problemas encontrados y cómo se resolvieron:** 
  1. *Modelos de embeddings vs generativos:* Inicialmente `all-minilm` devolvía un aviso en consola al ejecutarse sin texto; se verificó que los modelos de embeddings solo transforman texto en arrays numéricos y se añadió `phi3` para la generación de texto del bloque RAG.
  2. *Comunicación local SQL Server - Ollama:* Se habilitó la opción avanzada `external rest endpoint enabled` mediante `sp_configure` para permitir que SQL Server se comunique con la API local de Ollama en el puerto `11434`.
* **Mejoras futuras:** Implementar índices vectoriales aproximados (`CREATE VECTOR INDEX` con DiskANN) cuando el volumen de artículos supere las decenas de miles de registros, e integrar el procedimiento almacenado `sp_AsistenteSoporteRAG` con una interfaz web ligera para los técnicos del centro de soporte.