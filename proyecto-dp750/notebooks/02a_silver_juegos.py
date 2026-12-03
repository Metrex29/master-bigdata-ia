# Databricks notebook source
# MAGIC %md
# MAGIC # 02a · Silver juegos (SCD tipo 2)
# MAGIC 1. Lee de bronze solo las filas de la carga indicada.
# MAGIC 2. Aplica las reglas de calidad; lo que no pasa va a `silver.rechazos`.
# MAGIC 3. Quita duplicados por `appid`.
# MAGIC 4. `MERGE` con historial: si cambia el precio, el nombre, los géneros, etc. se cierra la fila actual y se inserta una versión nueva.

# COMMAND ----------

dbutils.widgets.text("catalogo", "proyecto_dp750_steam")
dbutils.widgets.text("carga", "carga_1")
catalogo = dbutils.widgets.get("catalogo")
carga = dbutils.widgets.get("carga")

import os, sys
sys.path.append(os.path.abspath("../src"))
from calidad import REGLAS_JUEGOS, aplicar_reglas, deduplicar, a_rechazos, hash_atributos, guardar_carga
from pyspark.sql import functions as F

spark.sql(f"USE CATALOG {catalogo}")

# COMMAND ----------

spark.sql("""
CREATE TABLE IF NOT EXISTS silver.rechazos (
  fuente STRING, carga STRING, motivo STRING, registro STRING, fecha_rechazo TIMESTAMP
) COMMENT 'Registros que no cumplen las reglas de calidad, con el motivo'
""")
spark.sql("""
CREATE TABLE IF NOT EXISTS silver.metricas_calidad (
  fuente STRING, carga STRING, leidos BIGINT, rechazados BIGINT, duplicados BIGINT,
  insertados BIGINT, actualizados BIGINT, fecha TIMESTAMP
) COMMENT 'Métricas de cada carga por fuente'
""")
spark.sql("""
CREATE TABLE IF NOT EXISTS silver.juegos (
  juego_sk BIGINT GENERATED ALWAYS AS IDENTITY,
  appid BIGINT NOT NULL,
  nombre STRING, fecha_lanzamiento DATE, precio DOUBLE, desarrolladora STRING, editora STRING,
  generos STRING, genero_principal STRING, positivas BIGINT, negativas BIGINT, propietarios STRING,
  pico_jugadores BIGINT, metacritic BIGINT, windows BOOLEAN, mac BOOLEAN, linux BOOLEAN,
  hash STRING,
  valido_desde TIMESTAMP, valido_hasta TIMESTAMP, es_actual BOOLEAN
) COMMENT 'Catálogo de juegos de Steam con historial de cambios (SCD tipo 2)'
""")

# COMMAND ----------

ATRIBUTOS = ["nombre", "fecha_lanzamiento", "precio", "desarrolladora", "editora", "generos", "genero_principal",
             "positivas", "negativas", "propietarios", "pico_jugadores", "metacritic", "windows", "mac", "linux"]

entrada = spark.table("bronze.juegos_raw").filter(F.col("_carga") == carga)
leidos = entrada.count()

validos, rechazados = aplicar_reglas(entrada, REGLAS_JUEGOS)
guardar_carga(spark, a_rechazos(rechazados, "juegos", carga), "silver.rechazos", "juegos", carga)
n_rechazados = rechazados.count()

n_validos = validos.count()
limpios = deduplicar(validos, ["appid"], "_fecha_ingesta")
n_duplicados = n_validos - limpios.count()

limpios = (
    limpios
    .withColumn("nombre", F.trim("nombre"))
    .withColumn("fecha_lanzamiento", F.expr(
        "coalesce(try_to_date(fecha_lanzamiento, 'MMM d, yyyy'), try_to_date(fecha_lanzamiento, 'MMM yyyy'))"))
    .withColumn("generos", F.expr("nullif(generos, '')"))
    .withColumn("genero_principal", F.coalesce(F.expr("try_element_at(split(generos, ','), 1)"), F.lit("Sin género")))
    .select("appid", *ATRIBUTOS, "_fecha_ingesta")
    .withColumn("hash", hash_atributos(*ATRIBUTOS))
)
limpios.createOrReplaceTempView("juegos_entrada")
print(f"leidos={leidos} rechazados={n_rechazados} duplicados={n_duplicados}")

# COMMAND ----------

# MAGIC %md
# MAGIC Patrón SCD2 con un solo `MERGE`: las filas que cambian entran dos veces,
# MAGIC una con `merge_key` (para cerrar la versión actual) y otra con `merge_key = NULL` (para insertar la nueva).

# COMMAND ----------

columnas = ", ".join(["appid", *ATRIBUTOS, "hash"])
valores = ", ".join(f"s.{c}" for c in ["appid", *ATRIBUTOS, "hash"])
resultado = spark.sql(f"""
MERGE INTO silver.juegos t
USING (
  SELECT e.appid AS merge_key, e.* FROM juegos_entrada e
  UNION ALL
  SELECT NULL AS merge_key, e.*
  FROM juegos_entrada e
  JOIN silver.juegos j ON j.appid = e.appid AND j.es_actual AND j.hash <> e.hash
) s
ON t.appid = s.merge_key AND t.es_actual
WHEN MATCHED AND t.hash <> s.hash THEN
  UPDATE SET t.es_actual = false, t.valido_hasta = s._fecha_ingesta
WHEN NOT MATCHED THEN
  INSERT ({columnas}, valido_desde, valido_hasta, es_actual)
  VALUES ({valores}, s._fecha_ingesta, NULL, true)
""").first()
display(spark.createDataFrame([resultado]))

# COMMAND ----------

metricas = spark.createDataFrame(
    [("juegos", carga, leidos, n_rechazados, n_duplicados,
      int(resultado["num_inserted_rows"]), int(resultado["num_updated_rows"]))],
    "fuente string, carga string, leidos long, rechazados long, duplicados long, insertados long, actualizados long",
).withColumn("fecha", F.current_timestamp())
guardar_carga(spark, metricas, "silver.metricas_calidad", "juegos", carga)

display(spark.sql("SELECT es_actual, count(*) filas FROM silver.juegos GROUP BY es_actual"))
