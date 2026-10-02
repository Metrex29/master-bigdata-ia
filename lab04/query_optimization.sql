DECLARE @StartDate date = '20080101';

SELECT
    h.SalesOrderID,
    h.OrderDate,
    p.ProductID,
    p.Name AS ProductName,
    d.OrderQty,
    d.UnitPrice,
    d.LineTotal
FROM SalesLT.SalesOrderHeader AS h
INNER JOIN SalesLT.SalesOrderDetail AS d
    ON d.SalesOrderID = h.SalesOrderID
INNER JOIN SalesLT.Product AS p
    ON p.ProductID = d.ProductID
WHERE h.OrderDate >= @StartDate;