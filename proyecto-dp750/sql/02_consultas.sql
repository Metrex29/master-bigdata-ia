-- Consultas de comprobación y análisis.
USE CATALOG proyecto_dp750_carlos;

-- Métricas de calidad por carga
SELECT fuente, carga, leidos, rechazados, duplicados, insertados, actualizados
FROM silver.metricas_calidad ORDER BY carga, fuente;

-- Motivos de rechazo
SELECT fuente, carga, motivo, count(*) AS filas
FROM silver.rechazos GROUP BY ALL ORDER BY carga, fuente, filas DESC;

-- Origen vs resultado (por carga)
SELECT 'bronze' AS capa, _carga AS carga, count(*) AS filas FROM bronze.pedidos_raw GROUP BY _carga
UNION ALL
SELECT 'silver', 'acumulado', count(*) FROM silver.pedidos;

-- SCD2: un cliente que cambió en la carga 2 tiene dos versiones
SELECT cliente_id, direccion, segmento, valido_desde, valido_hasta, es_actual
FROM silver.clientes WHERE cliente_id = 150 ORDER BY valido_desde;

-- Historial Delta de silver.pedidos: cada MERGE es una versión
SELECT version, timestamp, operation,
       operationMetrics.numTargetRowsInserted AS insertadas,
       operationMetrics.numTargetRowsUpdated  AS actualizadas
FROM (DESCRIBE HISTORY silver.pedidos) ORDER BY version;

-- Time travel: estado de un pedido antes y después de la carga 2
SELECT 'version 1' AS momento, pedido_id, estado FROM silver.pedidos VERSION AS OF 1 WHERE pedido_id = 102
UNION ALL
SELECT 'actual', pedido_id, estado FROM silver.pedidos WHERE pedido_id = 102;

-- Data marts
SELECT anio, round(sum(importe_total) / 1e6, 1) AS millones, sum(pedidos) AS pedidos
FROM gold.mart_ventas_mensuales GROUP BY anio ORDER BY anio;

SELECT transportista, sum(envios) AS envios, round(avg(dias_medios), 1) AS dias_medios, round(avg(pct_retraso), 1) AS pct_retraso
FROM gold.mart_rendimiento_envios GROUP BY transportista ORDER BY pct_retraso;

SELECT * FROM gold.mart_top_clientes WHERE pais = 'FRANCE' ORDER BY ranking;

-- Validaciones del job
SELECT carga, comprobacion, ok, detalle FROM silver.validaciones ORDER BY fecha DESC;
