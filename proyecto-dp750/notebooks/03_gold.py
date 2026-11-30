# Databricks notebook source
# MAGIC %md
# MAGIC # 03 · Gold: modelo dimensional y data marts
# MAGIC - `dim_cliente` (versión actual del SCD2, con país y región), `dim_fecha`, `fact_pedidos`.
# MAGIC - Tres data marts: ventas mensuales, rendimiento de envíos y mejores clientes por país.
# MAGIC
# MAGIC Gold se recalcula entero desde silver en cada ejecución (`CREATE OR REPLACE`): son tablas derivadas,
# MAGIC el historial ya está en silver y así no hay riesgo de que gold y silver se desalineen.

# COMMAND ----------

dbutils.widgets.text("catalogo", "proyecto_dp750_carlos")
catalogo = dbutils.widgets.get("catalogo")
spark.sql(f"USE CATALOG {catalogo}")

# COMMAND ----------

spark.sql("""
CREATE OR REPLACE TABLE gold.dim_cliente
COMMENT 'Versión actual de cada cliente con país y región'
AS SELECT c.cliente_sk, c.cliente_id, c.nombre, c.direccion, c.telefono, c.segmento, c.saldo,
          n.n_name AS pais, r.r_name AS region, c.valido_desde
FROM silver.clientes c
JOIN samples.tpch.nation n ON n.n_nationkey = c.pais_id
JOIN samples.tpch.region r ON r.r_regionkey = n.n_regionkey
WHERE c.es_actual
""")

spark.sql("""
CREATE OR REPLACE TABLE gold.dim_fecha
COMMENT 'Calendario 1992-1998'
AS SELECT CAST(date_format(d, 'yyyyMMdd') AS INT) AS fecha_id, d AS fecha,
          year(d) AS anio, quarter(d) AS trimestre, month(d) AS mes,
          date_format(d, 'MMMM') AS nombre_mes, dayofweek(d) AS dia_semana
FROM (SELECT explode(sequence(DATE'1992-01-01', DATE'1998-12-31', INTERVAL 1 DAY)) AS d)
""")

spark.sql("""
CREATE OR REPLACE TABLE gold.fact_pedidos
COMMENT 'Un registro por pedido con su envío'
AS SELECT p.pedido_id, p.cliente_id,
          CAST(date_format(p.fecha_pedido, 'yyyyMMdd') AS INT) AS fecha_id,
          p.estado, p.prioridad, p.importe,
          e.transportista, e.estado_envio, e.dias_entrega, e.con_retraso
FROM silver.pedidos p
LEFT JOIN silver.envios e ON e.pedido_id = p.pedido_id
""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Data marts

# COMMAND ----------

spark.sql("""
CREATE OR REPLACE TABLE gold.mart_ventas_mensuales
COMMENT 'Ventas por mes, región y segmento'
AS SELECT f.anio, f.mes,
          coalesce(c.region, 'SIN CLIENTE VÁLIDO') AS region,
          coalesce(c.segmento, 'SIN CLIENTE VÁLIDO') AS segmento,
          count(*) AS pedidos, round(sum(p.importe), 2) AS importe_total,
          round(avg(p.importe), 2) AS ticket_medio
FROM gold.fact_pedidos p
JOIN gold.dim_fecha f ON f.fecha_id = p.fecha_id
LEFT JOIN gold.dim_cliente c ON c.cliente_id = p.cliente_id  -- LEFT: no perder ventas de clientes rechazados
GROUP BY ALL
""")

spark.sql("""
CREATE OR REPLACE TABLE gold.mart_rendimiento_envios
COMMENT 'Días de entrega y porcentaje de retrasos por transportista y mes'
AS SELECT f.anio, f.mes, p.transportista,
          count(*) AS envios,
          round(avg(p.dias_entrega), 2) AS dias_medios,
          round(100 * avg(CAST(p.con_retraso AS INT)), 2) AS pct_retraso,
          sum(CASE WHEN p.estado_envio = 'EN_TRANSITO' THEN 1 ELSE 0 END) AS en_transito
FROM gold.fact_pedidos p
JOIN gold.dim_fecha f ON f.fecha_id = p.fecha_id
WHERE p.transportista IS NOT NULL
GROUP BY ALL
""")

spark.sql("""
CREATE OR REPLACE TABLE gold.mart_top_clientes
COMMENT 'Los 10 clientes con más compra de cada país'
AS SELECT * FROM (
  SELECT c.pais, c.region, c.cliente_id, c.nombre, c.segmento,
         count(*) AS pedidos, round(sum(p.importe), 2) AS importe_total,
         rank() OVER (PARTITION BY c.pais ORDER BY sum(p.importe) DESC) AS ranking
  FROM gold.fact_pedidos p
  JOIN gold.dim_cliente c ON c.cliente_id = p.cliente_id
  GROUP BY c.pais, c.region, c.cliente_id, c.nombre, c.segmento
) WHERE ranking <= 10
""")

# COMMAND ----------

for t in ["dim_cliente", "dim_fecha", "fact_pedidos", "mart_ventas_mensuales", "mart_rendimiento_envios", "mart_top_clientes"]:
    print(f"gold.{t:25} {spark.table(f'gold.{t}').count():>10,}")
