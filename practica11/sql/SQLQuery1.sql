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