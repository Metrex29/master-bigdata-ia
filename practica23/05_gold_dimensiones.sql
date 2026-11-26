-- Resultado esperado: Product 10, Store 4, Customer 7
-- ============================================================
-- 3.3  Dim_Product  —  SCD tipo 1  (carga inicial)
-- ============================================================
-- Special dimension member para lookups fallidos
INSERT INTO gold.Dim_Product
VALUES (-1, 'N/A', 'Desconocido', 'Desconocido', 'Desconocido', 'Desconocido', NULL, SYSDATETIME());

INSERT INTO gold.Dim_Product
SELECT
    ROW_NUMBER() OVER (ORDER BY s.ProductCode) AS Product_SK,
    s.ProductCode, s.ProductName, s.Subcategory, s.Category, s.Brand,
    CAST(s.ListPrice AS decimal(10,2)),
    SYSDATETIME()
FROM LH_Silver.dbo.dim_producto_src AS s;

-- ============================================================
--       Dim_Store  —  SCD tipo 1
-- ============================================================
INSERT INTO gold.Dim_Store
VALUES (-1, 'N/A', 'Desconocido', 'Desconocido', 'Desconocido', 'Desconocido', SYSDATETIME());

INSERT INTO gold.Dim_Store
SELECT
    ROW_NUMBER() OVER (ORDER BY s.StoreCode) AS Store_SK,
    s.StoreCode, s.StoreName, s.City, s.Region, s.Channel, SYSDATETIME()
FROM LH_Silver.dbo.dim_tienda_src AS s;

-- ============================================================
--       Dim_Customer  —  SCD tipo 2  (carga inicial: todo vigente)
-- ============================================================
INSERT INTO gold.Dim_Customer
VALUES (-1, 'N/A', 'Desconocido', 'Desconocido', 'Desconocido', 'Desconocido',
        'n/a', '1900-01-01', '9999-12-31', 1, SYSDATETIME());

INSERT INTO gold.Dim_Customer
SELECT
    ROW_NUMBER() OVER (ORDER BY s.CustomerCode) AS Customer_SK,
    s.CustomerCode, s.FullName, s.City, s.Country, s.Segment, s.Email,
    CAST('2024-01-01' AS date) AS RecStartDate,
    CAST('9999-12-31' AS date) AS RecEndDate,
    1                          AS RecIsCurrent,
    SYSDATETIME()
FROM LH_Silver.dbo.dim_cliente_src AS s;

-- Verificación
SELECT 'Product' AS Dim, COUNT(*) AS Filas FROM gold.Dim_Product
UNION ALL SELECT 'Store',    COUNT(*) FROM gold.Dim_Store
UNION ALL SELECT 'Customer', COUNT(*) FROM gold.Dim_Customer;
