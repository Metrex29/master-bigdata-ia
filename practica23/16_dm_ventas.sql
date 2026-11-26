-- Extra 1 - Datamart de Ventas (warehouse DM_Ventas)
-- Resultado esperado: tabla dbo.ventas_mensuales; suma de VentasNetas = 1537141.92
CREATE TABLE dbo.ventas_mensuales AS
SELECT d.Year, d.YearMonth, p.Category, p.Subcategory, s.Channel,
       SUM(f.Quantity) AS Unidades,
       COUNT(DISTINCT f.OrderNumber) AS Pedidos,
       CAST(SUM(f.NetAmount) AS decimal(14,2)) AS VentasNetas,
       CAST(SUM(f.DiscountAmount) AS decimal(14,2)) AS Descuento
FROM WH_Gold.gold.Fact_Sales AS f
JOIN WH_Gold.gold.Dim_Date AS d ON d.DateKey = f.OrderDateKey
JOIN WH_Gold.gold.Dim_Product AS p ON p.Product_SK = f.Product_SK
JOIN WH_Gold.gold.Dim_Store AS s ON s.Store_SK = f.Store_SK
GROUP BY d.Year, d.YearMonth, p.Category, p.Subcategory, s.Channel;

SELECT COUNT(*) AS Filas, SUM(VentasNetas) AS VentasNetas FROM dbo.ventas_mensuales;
