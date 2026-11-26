-- Extra 2 - Datamart de Logística (warehouse DM_Logistica)
-- Resultado esperado: tabla dbo.envios_tienda_mes; DiasMediosEnvio entre 1 y 7 (media ~4)
CREATE TABLE dbo.envios_tienda_mes AS
SELECT t.StoreName, t.Channel, dS.YearMonth AS MesEnvio,
       COUNT(*) AS Lineas,
       CAST(AVG(CAST(DATEDIFF(day, dO.FullDate, dS.FullDate) AS decimal(6,2))) AS decimal(6,2)) AS DiasMediosEnvio,
       CAST(SUM(f.NetAmount) AS decimal(14,2)) AS VentasEnviadas
FROM WH_Gold.gold.Fact_Sales AS f
JOIN WH_Gold.gold.Dim_Date AS dO ON dO.DateKey = f.OrderDateKey
JOIN WH_Gold.gold.Dim_Date AS dS ON dS.DateKey = f.ShipDateKey
JOIN WH_Gold.gold.Dim_Store AS t ON t.Store_SK = f.Store_SK
GROUP BY t.StoreName, t.Channel, dS.YearMonth;

SELECT StoreName, SUM(Lineas) AS Lineas,
       CAST(SUM(DiasMediosEnvio * Lineas) / SUM(Lineas) AS decimal(6,2)) AS DiasMediosEnvio
FROM dbo.envios_tienda_mes GROUP BY StoreName;
