/* Ejercicio 1 - Validaciones tras ejecutar 01_modelo_ventas.sql
   Esperado: Clientes 10 | Productos 12 | Tiendas 4 | Ventas 30 | FilasVista 30 */

SELECT DB_NAME() AS BaseDeDatos, ORIGINAL_LOGIN() AS UsuarioConectado;

SELECT
    (SELECT COUNT(*) FROM dbo.Clientes)  AS Clientes,
    (SELECT COUNT(*) FROM dbo.Productos) AS Productos,
    (SELECT COUNT(*) FROM dbo.Tiendas)   AS Tiendas,
    (SELECT COUNT(*) FROM dbo.Ventas)    AS Ventas,
    (SELECT COUNT(*) FROM etl.vw_ventas_extraccion) AS FilasVista;

SELECT TOP (10) * FROM etl.vw_ventas_extraccion;

SELECT Categoria, SUM(ImporteNeto) AS VentasNetas
FROM etl.vw_ventas_extraccion
GROUP BY Categoria
ORDER BY VentasNetas DESC;

SELECT NombreTienda, Canal,
       COUNT(DISTINCT NumeroFactura) AS NumeroFacturas,
       SUM(ImporteNeto) AS VentasNetas
FROM etl.vw_ventas_extraccion
GROUP BY NombreTienda, Canal
ORDER BY VentasNetas DESC;

SELECT ClienteId, NombreCliente,
       COUNT(DISTINCT NumeroFactura) AS NumeroFacturas,
       SUM(ImporteNeto) AS VentasNetas
FROM etl.vw_ventas_extraccion
GROUP BY ClienteId, NombreCliente
ORDER BY VentasNetas DESC;

/* Consulta que usará la actividad Copy de ADF (Source > Query) */
SELECT *, SYSUTCDATETIME() AS FechaExtraccionUtc
FROM etl.vw_ventas_extraccion;
