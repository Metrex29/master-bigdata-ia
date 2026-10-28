-- ============================================================================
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
