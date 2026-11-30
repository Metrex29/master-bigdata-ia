-- Optimización: misma consulta antes y después de liquid clustering + OPTIMIZE.
-- Resultado medido: antes 400 ficheros leídos de 400, 812 MB, 1,62 s; después 1 de 16 (15 podados), 10,8 MB, 0,74 s.
-- Requiere haber ejecutado notebooks/05_preparar_optimizacion.py (tabla con 400 ficheros desordenados).
-- Se ejecuta en el SQL warehouse; las métricas (ficheros leídos/podados, bytes, tiempo) salen del
-- Query Profile o de la API de historial de consultas.
USE CATALOG proyecto_dp750_carlos;
SET use_cached_result = false;

-- ANTES
DESCRIBE DETAIL gold.lineas_pedido;   -- numFiles, clusteringColumns

SELECT l_shipmode,
       count(*) AS lineas,
       round(sum(l_extendedprice * (1 - l_discount)), 2) AS ingresos
FROM gold.lineas_pedido
WHERE l_shipdate BETWEEN DATE'1996-03-01' AND DATE'1996-03-31'
GROUP BY l_shipmode
ORDER BY l_shipmode;

-- OPTIMIZACIÓN: clustering por la columna que se filtra y reescritura de ficheros
ALTER TABLE gold.lineas_pedido CLUSTER BY (l_shipdate);
OPTIMIZE gold.lineas_pedido FULL;

-- DESPUÉS
DESCRIBE DETAIL gold.lineas_pedido;

SELECT l_shipmode,
       count(*) AS lineas,
       round(sum(l_extendedprice * (1 - l_discount)), 2) AS ingresos
FROM gold.lineas_pedido
WHERE l_shipdate BETWEEN DATE'1996-03-01' AND DATE'1996-03-31'
GROUP BY l_shipmode
ORDER BY l_shipmode;

DESCRIBE HISTORY gold.lineas_pedido;
