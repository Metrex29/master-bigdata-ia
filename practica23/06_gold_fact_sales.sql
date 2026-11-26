-- Resultado esperado: 1200 filas y 0 lookups fallidos
-- ============================================================
-- 3.4  Fact_Sales  —  grain: una fila por línea de pedido
-- ============================================================
INSERT INTO gold.Fact_Sales
SELECT
-- La clave de fecha se CALCULA, no se busca (ventaja del formato YYYYMMDD)
    ISNULL(dOrd.DateKey, -1)   AS OrderDateKey,
    ISNULL(dShp.DateKey, -1)   AS ShipDateKey,
-- El resto se resuelve por lookup contra la versión vigente
    ISNULL(p.Product_SK,  -1)  AS Product_SK,
    ISNULL(c.Customer_SK, -1)  AS Customer_SK,
    ISNULL(t.Store_SK,    -1)  AS Store_SK,
    v.OrderNumber,
    v.OrderLine,
    CAST(v.Quantity       AS int),
    CAST(v.UnitPrice      AS decimal(10,2)),
    CAST(v.GrossAmount    AS decimal(12,2)),
    CAST(v.DiscountAmount AS decimal(10,2)),
    CAST(v.NetAmount      AS decimal(12,2)),
    SYSDATETIME()
FROM LH_Silver.dbo.ventas AS v
LEFT JOIN gold.Dim_Date     AS dOrd ON dOrd.FullDate = v.OrderDate
LEFT JOIN gold.Dim_Date     AS dShp ON dShp.FullDate = v.ShipDate
LEFT JOIN gold.Dim_Product  AS p    ON p.ProductCode  = v.ProductCode
LEFT JOIN gold.Dim_Store    AS t    ON t.StoreCode    = v.StoreCode
LEFT JOIN gold.Dim_Customer AS c    ON c.CustomerCode = v.CustomerCode
                                   AND c.RecIsCurrent = 1;   -- ⭐ versión VIGENTE

-- Auditoría de integridad: ¿cuántos lookups han fallado?
SELECT
    SUM(CASE WHEN Product_SK  = -1 THEN 1 ELSE 0 END) AS ProductoDesconocido,
    SUM(CASE WHEN Customer_SK = -1 THEN 1 ELSE 0 END) AS ClienteDesconocido,
    SUM(CASE WHEN Store_SK    = -1 THEN 1 ELSE 0 END) AS TiendaDesconocida,
    SUM(CASE WHEN OrderDateKey = -1 THEN 1 ELSE 0 END) AS FechaDesconocida,
    COUNT(*) AS TotalFilas
FROM gold.Fact_Sales;
