/*
	View:      vw_ProductSalesAnalysis
	Purpose:   Summarize product sales by category, quantity, revenue, price, and order count.
	Author:    GitHub Copilot
*/
CREATE OR ALTER VIEW SalesLT.vw_ProductSalesAnalysis
AS
	SELECT
		p.ProductID,
		p.Name AS ProductName,
		pc.Name AS CategoryName,
		COALESCE(SUM(sod.OrderQty), 0) AS TotalQuantitySold,
		COALESCE(SUM(sod.LineTotal), 0.00) AS TotalRevenue,
		AVG(sod.UnitPrice) AS AverageSalePrice,
		COUNT(DISTINCT sod.SalesOrderID) AS NumberOfOrders
	FROM SalesLT.Product AS p
	LEFT JOIN SalesLT.ProductCategory AS pc
		ON pc.ProductCategoryID = p.ProductCategoryID
	LEFT JOIN SalesLT.SalesOrderDetail AS sod
		ON sod.ProductID = p.ProductID
	GROUP BY
		p.ProductID,
		p.Name,
		pc.Name;
GO
