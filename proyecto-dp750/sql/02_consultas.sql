-- Consultas de comprobación y análisis.
USE CATALOG proyecto_dp750_steam;

-- Métricas de calidad por carga
SELECT fuente, carga, leidos, rechazados, duplicados, insertados, actualizados
FROM silver.metricas_calidad ORDER BY carga, fuente;

-- Motivos de rechazo
SELECT fuente, carga, motivo, count(*) AS filas
FROM silver.rechazos GROUP BY ALL ORDER BY carga, fuente, filas DESC;

-- Origen vs resultado
SELECT 'bronze' AS capa, _carga AS carga, count(*) AS filas FROM bronze.resenas_raw GROUP BY _carga
UNION ALL
SELECT 'silver', 'acumulado', count(*) FROM silver.resenas;

-- SCD2: un juego rebajado en la carga 2 tiene dos versiones
SELECT appid, nombre, precio, valido_desde, valido_hasta, es_actual
FROM silver.juegos
WHERE appid IN (SELECT appid FROM silver.juegos GROUP BY appid HAVING count(*) > 1 ORDER BY appid LIMIT 2)
ORDER BY appid, valido_desde;

-- La reseña conserva el precio que tenía el juego cuando se cargó
SELECT j.nombre, f.fecha_creacion, f.precio_en_carga, j.precio AS precio_actual
FROM gold.fact_resenas f JOIN gold.dim_juego j ON j.appid = f.appid AND j.es_actual
WHERE f.precio_en_carga <> j.precio LIMIT 10;

-- Historial Delta de silver.resenas: cada MERGE es una versión
SELECT version, timestamp, operation,
       operationMetrics.numTargetRowsInserted AS insertadas,
       operationMetrics.numTargetRowsUpdated  AS actualizadas
FROM (DESCRIBE HISTORY silver.resenas) ORDER BY version;

-- Time travel: una reseña editada antes y después de la carga 2
-- (la versión 1 es el MERGE de la carga 1)
SELECT 'version 1' AS momento, resena_id, recomendado, fecha_actualizacion
FROM silver.resenas VERSION AS OF 1 WHERE resena_id = (SELECT min(resena_id) FROM silver.resenas WHERE fecha_modificacion IS NOT NULL)
UNION ALL
SELECT 'actual', resena_id, recomendado, fecha_actualizacion
FROM silver.resenas WHERE resena_id = (SELECT min(resena_id) FROM silver.resenas WHERE fecha_modificacion IS NOT NULL);

-- Data marts
SELECT * FROM gold.mart_valoracion_generos ORDER BY resenas DESC;

SELECT anio, sum(resenas) AS resenas, round(100 * sum(positivas) / sum(resenas), 1) AS pct_positivas
FROM gold.mart_resenas_mensuales GROUP BY anio ORDER BY anio;

SELECT * FROM gold.mart_top_juegos WHERE genero_principal = 'Action' ORDER BY ranking;

-- Validaciones del job
SELECT carga, fase, comprobacion, ok, detalle FROM silver.validaciones ORDER BY fecha DESC;
