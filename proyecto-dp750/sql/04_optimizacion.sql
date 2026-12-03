-- Optimización: misma consulta antes y después de liquid clustering + OPTIMIZE.
-- Requiere haber ejecutado notebooks/05_preparar_optimizacion.py (tabla con 400 ficheros desordenados).
-- Se ejecuta en el SQL warehouse; las métricas (ficheros leídos/podados, bytes, tiempo) salen del Query Profile.
USE CATALOG proyecto_dp750_steam;
SET use_cached_result = false;

-- ANTES
DESCRIBE DETAIL gold.resenas_opt;   -- numFiles, clusteringColumns

SELECT idioma, count(*) AS resenas, round(100 * avg(CAST(recomendado AS INT)), 1) AS pct_positivas
FROM gold.resenas_opt
WHERE fecha_creacion >= TIMESTAMP'2022-03-01' AND fecha_creacion < TIMESTAMP'2022-04-01'
GROUP BY idioma
ORDER BY resenas DESC;

-- OPTIMIZACIÓN: clustering por la columna que se filtra y reescritura de ficheros
ALTER TABLE gold.resenas_opt CLUSTER BY (fecha_creacion);
OPTIMIZE gold.resenas_opt FULL;

-- DESPUÉS
DESCRIBE DETAIL gold.resenas_opt;

SELECT idioma, count(*) AS resenas, round(100 * avg(CAST(recomendado AS INT)), 1) AS pct_positivas
FROM gold.resenas_opt
WHERE fecha_creacion >= TIMESTAMP'2022-03-01' AND fecha_creacion < TIMESTAMP'2022-04-01'
GROUP BY idioma
ORDER BY resenas DESC;

DESCRIBE HISTORY gold.resenas_opt;
