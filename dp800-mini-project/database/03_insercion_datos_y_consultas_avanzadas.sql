USE SoporteInteligenteDB;
GO

-- 1. Inserción de Categorías
INSERT INTO Categorias (NombreCategoria, NivelCriticidad) VALUES
('Motor de Base de Datos y Permisos', 4),
('Conectividad y Redes', 5),
('Rendimiento y Memoria', 3),
('Seguridad e Infraestructura Confidencial', 5);

-- 2. Inserción de Usuarios
INSERT INTO Usuarios (Nombre, Email, Rol) VALUES
('Carlos Admin', 'carlos.admin@empresa.local', 'Admin'),
('Laura Soporte', 'laura.n1@empresa.local', 'SoporteN1'),
('Miguel Especialista', 'miguel.n2@empresa.local', 'SoporteN2');

-- 3. Inserción de Artículos de Soporte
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

-- 4. Comprobación del Trigger de Auditoría (llenado automáticamente tras los INSERT)
SELECT * FROM LogAuditoriaArticulos;
GO

-- 5. Consulta T-SQL Avanzada (CTE + Window Functions + JSON)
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
GO