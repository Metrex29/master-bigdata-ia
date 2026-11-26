-- Resultado esperado: 1462 filas en gold.Dim_Date
-- ============================================================
-- 3.2  Dim_Date  (2024-01-01 a 2027-12-31)
-- ============================================================
WITH d0 AS (SELECT 0 AS n UNION ALL SELECT 1 UNION ALL SELECT 2 UNION ALL SELECT 3
            UNION ALL SELECT 4 UNION ALL SELECT 5 UNION ALL SELECT 6 UNION ALL SELECT 7
            UNION ALL SELECT 8 UNION ALL SELECT 9),
nums AS (SELECT (a.n + b.n*10 + c.n*100 + e.n*1000) AS i
         FROM d0 a CROSS JOIN d0 b CROSS JOIN d0 c CROSS JOIN d0 e),
cal AS (SELECT DATEADD(day, i, CAST('2024-01-01' AS date)) AS FullDate
        FROM nums WHERE i <= 1460)
INSERT INTO gold.Dim_Date
SELECT
    CAST(FORMAT(FullDate, 'yyyyMMdd') AS int)                       AS DateKey,
    FullDate,
    YEAR(FullDate)                                                  AS Year,
    DATEPART(quarter, FullDate)                                     AS Quarter,
    'Q' + CAST(DATEPART(quarter, FullDate) AS varchar(1))           AS QuarterName,
    MONTH(FullDate)                                                 AS Month,
    DATENAME(month, FullDate)                                       AS MonthName,
    FORMAT(FullDate, 'yyyy-MM')                                     AS YearMonth,
    DAY(FullDate)                                                   AS Day,
    DATEPART(weekday, FullDate)                                     AS DayOfWeek,
    DATENAME(weekday, FullDate)                                     AS DayName,
    CASE WHEN DATEPART(weekday, FullDate) IN (1,7) THEN 1 ELSE 0 END AS IsWeekend
FROM cal;

-- Special dimension member: fecha desconocida
INSERT INTO gold.Dim_Date VALUES
 (-1, '1900-01-01', 1900, 1, 'Q1', 1, 'Desconocido', '1900-01', 1, 1, 'Desconocido', 0);

SELECT COUNT(*) AS FilasDimDate FROM gold.Dim_Date;   -- esperado: 1462
