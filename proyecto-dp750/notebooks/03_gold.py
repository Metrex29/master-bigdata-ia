# Databricks notebook source
# MAGIC %md
# MAGIC # 03 · Gold: modelo dimensional y data marts
# MAGIC - `dim_juego` (todas las versiones del SCD2), `dim_fecha`, `fact_resenas`.
# MAGIC - `fact_resenas` apunta a la versión del juego vigente cuando se cargó la reseña (`juego_sk`):
# MAGIC   así una reseña de 2022 queda con el precio de 2022 aunque el juego se rebaje después.
# MAGIC - Tres data marts: valoración por género, reseñas por mes y mejores juegos por género.
# MAGIC
# MAGIC Gold se recalcula entero desde silver en cada ejecución (`CREATE OR REPLACE`): son tablas derivadas,
# MAGIC el historial ya está en silver y así gold y silver no se pueden desalinear.

# COMMAND ----------

dbutils.widgets.text("catalogo", "proyecto_dp750_steam")
catalogo = dbutils.widgets.get("catalogo")
spark.sql(f"USE CATALOG {catalogo}")

# COMMAND ----------

spark.sql("""
CREATE OR REPLACE TABLE gold.dim_juego
COMMENT 'Juegos de Steam con todas sus versiones (SCD2). es_actual = versión vigente'
AS SELECT juego_sk, appid, nombre, genero_principal, generos, desarrolladora, editora,
          fecha_lanzamiento, year(fecha_lanzamiento) AS anio_lanzamiento, precio,
          CASE WHEN precio = 0 THEN 'Gratis' WHEN precio < 10 THEN '< 10' WHEN precio < 30 THEN '10-30'
               ELSE '>= 30' END AS rango_precio,
          metacritic, valido_desde, valido_hasta, es_actual
FROM silver.juegos
""")

spark.sql("""
CREATE OR REPLACE TABLE gold.dim_fecha
COMMENT 'Calendario 2010-2025'
AS SELECT CAST(date_format(d, 'yyyyMMdd') AS INT) AS fecha_id, d AS fecha,
          year(d) AS anio, quarter(d) AS trimestre, month(d) AS mes,
          date_format(d, 'MMMM') AS nombre_mes, dayofweek(d) AS dia_semana
FROM (SELECT explode(sequence(DATE'2010-01-01', DATE'2025-12-31', INTERVAL 1 DAY)) AS d)
""")

spark.sql("""
CREATE OR REPLACE TABLE gold.fact_resenas
COMMENT 'Una fila por reseña, con la versión del juego vigente cuando se cargó'
AS SELECT r.resena_id, r.appid, j.juego_sk,
          CAST(date_format(r.fecha_creacion, 'yyyyMMdd') AS INT) AS fecha_id,
          r.fecha_creacion, r.usuario_hash, r.idioma, r.recomendado, r.horas_jugadas, r.horas_al_resenar,
          r.votos_utiles, r.compra_steam, r.acceso_anticipado, j.precio AS precio_en_carga
FROM silver.resenas r
JOIN silver.juegos j
  ON j.appid = r.appid
 AND r.fecha_alta >= j.valido_desde
 AND r.fecha_alta < coalesce(j.valido_hasta, TIMESTAMP'9999-12-31')
""")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Data marts

# COMMAND ----------

spark.sql("""
CREATE OR REPLACE TABLE gold.mart_valoracion_generos
COMMENT 'Reseñas, porcentaje de positivas y horas jugadas por género principal'
AS SELECT j.genero_principal,
          count(DISTINCT f.appid) AS juegos,
          count(*) AS resenas,
          round(100 * avg(CAST(f.recomendado AS INT)), 2) AS pct_positivas,
          round(avg(f.horas_jugadas), 1) AS horas_medias,
          round(avg(j.precio), 2) AS precio_medio_actual
FROM gold.fact_resenas f
JOIN gold.dim_juego j ON j.appid = f.appid AND j.es_actual
GROUP BY ALL
""")

spark.sql("""
CREATE OR REPLACE TABLE gold.mart_resenas_mensuales
COMMENT 'Reseñas y porcentaje de positivas por mes e idioma'
AS SELECT d.anio, d.mes, f.idioma,
          count(*) AS resenas,
          sum(CAST(f.recomendado AS INT)) AS positivas,
          round(100 * avg(CAST(f.recomendado AS INT)), 2) AS pct_positivas,
          round(avg(f.horas_al_resenar), 1) AS horas_al_resenar
FROM gold.fact_resenas f
JOIN gold.dim_fecha d ON d.fecha_id = f.fecha_id
GROUP BY ALL
""")

spark.sql("""
CREATE OR REPLACE TABLE gold.mart_top_juegos
COMMENT 'Los 10 juegos con más reseñas de cada género principal'
AS SELECT * FROM (
  SELECT j.genero_principal, j.appid, j.nombre, j.desarrolladora, j.precio,
         count(*) AS resenas,
         round(100 * avg(CAST(f.recomendado AS INT)), 2) AS pct_positivas,
         rank() OVER (PARTITION BY j.genero_principal ORDER BY count(*) DESC) AS ranking
  FROM gold.fact_resenas f
  JOIN gold.dim_juego j ON j.appid = f.appid AND j.es_actual
  GROUP BY j.genero_principal, j.appid, j.nombre, j.desarrolladora, j.precio
) WHERE ranking <= 10
""")

# COMMAND ----------

for t in ["dim_juego", "dim_fecha", "fact_resenas", "mart_valoracion_generos", "mart_resenas_mensuales", "mart_top_juegos"]:
    print(f"gold.{t:25} {spark.table(f'gold.{t}').count():>10,}")
