# Ejemplo de un Data Vault en SQL Server 2025
1. Preparar SQL Server
![alt text](img/image.png)
2. Stage: recibir los datos originales
![alt text](img/image-1.png)
3. Raw Vault: crear los Hubs
![alt text](img/image-2.png)
### Insertamos una fila por clave de negocio. `ROW_NUMBER()` selecciona un registro estable por clave si aparece varias veces en Stage.
![alt text](img/image-3.png)
4. Raw Vault: crear los Satellites descriptivos
![alt text](img/image-4.png)
Cargamos las descripciones sin duplicar las observaciones repetidas de Stage:
![alt text](img/image-5.png)
5. Raw Vault: crear el Link y el Satellite de ventas
![alt text](img/image-6.png)
6. Simular un cambio y conservar el histórico
![alt text](img/image-7.png)
7. Business Vault: obtener el nombre vigente
![alt text](img/image-8.png)
8. Data Mart: una vista sencilla para analizar ventas
![alt text](img/image-9.png)
9. Comprobación final
![alt text](img/image-10.png)

10. Responde a las siguientes preguntas
    1. ¿Qué información almacena un **Hub** y qué información almacena un **Satellite**?
        Hub vs Satellite: El Hub guarda solo la clave de negocio única (ClienteID, ProductoID), su clave primaria técnica y datos de carga. El Satellite guarda los datos descriptivos que cambian con el tiempo (nombres, cantidades, fechas) y mantiene el historial de versiones
    2. ¿Por qué `Link_Venta` necesita referencias a los Hubs de cliente y producto?
        Referencias en Link_Venta: Porque los Hubs no se relacionan entre sí. El Link sirve de puente para unir el cliente con el producto que ha comprado mediante sus claves foráneas (HubClienteKey y HubProductoKey).
    3. ¿Qué ocurre con el valor antiguo del nombre de Ana después de insertar la nueva versión?
        Nombre antiguo de Ana: No se borra ni se actualiza; se queda guardado en Sat_Cliente con su fecha antigua y se inserta una fila nueva con el nombre nuevo y la nueva FechaCarga para no perder el histórico.
    4. ¿Por qué el Business Vault puede usar una vista sin copiar físicamente los datos?
        Vista en el Business Vault: Porque una vista solo guarda la consulta SQL y lee los datos al vuelo de las    tablas originales cuando haces un SELECT, ahorrando espacio y evitando duplicar datos.
    5. ¿Qué diferencia existe entre una vista de Data Mart y un Data Mart dimensional con tablas de hechos y dimensiones?
        Vista Data Mart vs Data Mart dimensional: La vista calcula los JOIN al momento sin guardar nada físicamente. Un Data Mart dimensional guarda los datos ya procesados en tablas físicas de hechos (Fact) y dimensiones (Dim), ocupando más espacio pero siendo mucho más rápido para consultas analíticas y BI.
    6. ¿Por qué `FechaCarga` es importante para la trazabilidad?
        Importancia de FechaCarga: Permite saber cuándo entró cada dato al sistema (distinto de FechaVenta), sirve para ordenar las versiones en los Satellites y permite auditar de qué carga vino cada registro.

## 11. Ejercicio
    ![alt text](img/image-11.png)
    ![alt text](img/image-12.png)
    ![alt text](img/image-13.png)
```sql
    -- insert stage
INSERT  INTO dbo.Stage_Ventas (
    VentaID,
    ClienteID,
    ClienteNombre,
    ProductoID,
    ProductoNombre,
    FechaVenta,
    Cantidad,
    FechaCarga,
    RecordSource
)
VALUES                        (4, 'C02', N'Luis Pérez', 'P01', N'Teclado', '2026-10-03', 5, '2026-10-15T10:00:00', 'TIENDA');

-- carga incremental (es decir si no existe se añade, si exsite pues no)
INSERT INTO Hub_Cliente (
    ClienteID,
    FechaCarga,
    RecordSource
)
SELECT DISTINCT s.ClienteID,
                s.FechaCarga,
                s.RecordSource
FROM   Stage_Ventas AS s
WHERE  NOT EXISTS (SELECT 1
                   FROM   dbo.Hub_Cliente AS h
                   WHERE  h.ClienteID = s.ClienteID);

SELECT *
FROM   Hub_Cliente;

-- ------------------------------------ ahora lo mismo pero con producto
INSERT INTO dbo.Hub_Producto (
    ProductoID,
    FechaCarga,
    RecordSource
)
SELECT DISTINCT s.ProductoID,
                s.FechaCarga,
                s.RecordSource
FROM   dbo.Stage_Ventas AS s
WHERE  NOT EXISTS (SELECT 1
                   FROM   dbo.Hub_Producto AS h
                   WHERE  h.ProductoID = s.ProductoID);

-- ahora linekar el cliente con el producto
INSERT INTO dbo.Link_Venta (
    VentaID,
    HubClienteKey,
    HubProductoKey,
    FechaCarga,
    RecordSource
)
SELECT s.VentaID,
       c.HubClienteKey,
       p.HubProductoKey,
       s.FechaCarga,
       s.RecordSource
FROM   dbo.Stage_Ventas AS s
       -- 1. Añade aquí el JOIN con Hub_Cliente
       INNER JOIN
       Hub_Cliente AS c
       ON s.ClienteID = c.ClienteID
       -- 2. Añade aquí el JOIN con Hub_Producto
       INNER JOIN
       Hub_Producto AS p
       ON s.ProductoID = p.ProductoID
-- 3. Añade aquí el WHERE NOT EXISTS contra Link_Venta
WHERE  NOT EXISTS (SELECT 1
                   FROM   Link_Venta AS l
                   WHERE  l.VentaID = s.VentaID);

--
INSERT INTO dbo.Sat_Venta (
    LinkVentaKey,
    FechaCarga,
    FechaVenta,
    Cantidad,
    RecordSource
)
SELECT l.LinkVentaKey,
       s.FechaCarga,
       s.FechaVenta,
       s.Cantidad,
       s.RecordSource
FROM   dbo.Stage_Ventas AS s
       INNER JOIN
       dbo.Link_Venta AS l
       ON s.VentaID = l.VentaID
WHERE  NOT EXISTS (SELECT 1
                   FROM   dbo.Sat_Venta AS sv
                   WHERE  sv.LinkVentaKey = l.LinkVentaKey);

SELECT   *
FROM     dbo.Vista_Mart_Ventas
ORDER BY VentaID;
´´´