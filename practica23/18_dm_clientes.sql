-- Extra 3 - Datamart de Clientes (warehouse DM_Clientes)
-- Resultado esperado: tabla dbo.clientes_resumen con 6 clientes; C001 con CiudadActual Zaragoza y 2 versiones
CREATE TABLE dbo.clientes_resumen AS
SELECT c.CustomerCode,
       MAX(CASE WHEN c.RecIsCurrent = 1 THEN c.FullName END) AS Nombre,
       MAX(CASE WHEN c.RecIsCurrent = 1 THEN c.City END) AS CiudadActual,
       MAX(CASE WHEN c.RecIsCurrent = 1 THEN c.Segment END) AS Segmento,
       COUNT(DISTINCT c.Customer_SK) AS Versiones,
       COUNT(DISTINCT f.OrderNumber) AS Pedidos,
       CAST(SUM(f.NetAmount) AS decimal(14,2)) AS VentasNetas
FROM WH_Gold.gold.Dim_Customer AS c
LEFT JOIN WH_Gold.gold.Fact_Sales AS f ON f.Customer_SK = c.Customer_SK
WHERE c.Customer_SK <> -1
GROUP BY c.CustomerCode;

SELECT * FROM dbo.clientes_resumen ORDER BY CustomerCode;
