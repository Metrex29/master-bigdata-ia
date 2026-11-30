# Databricks notebook source
# MAGIC %md
# MAGIC # 02a · Silver clientes (SCD tipo 2)
# MAGIC 1. Lee de bronze solo las filas de la carga indicada.
# MAGIC 2. Aplica las reglas de calidad; lo que no pasa va a `silver.rechazos`.
# MAGIC 3. Quita duplicados por `cliente_id`.
# MAGIC 4. `MERGE` con historial: si cambia algún atributo se cierra la fila actual y se inserta una nueva versión.

# COMMAND ----------

dbutils.widgets.text("catalogo", "proyecto_dp750_carlos")
dbutils.widgets.text("carga", "carga_1")
catalogo = dbutils.widgets.get("catalogo")
carga = dbutils.widgets.get("carga")

import os, sys
sys.path.append(os.path.abspath("../src"))
from calidad import REGLAS_CLIENTES, aplicar_reglas, deduplicar, a_rechazos, hash_atributos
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
CREATE TABLE IF NOT EXISTS silver.clientes (
  cliente_sk BIGINT GENERATED ALWAYS AS IDENTITY,
  cliente_id BIGINT NOT NULL,
  nombre STRING, direccion STRING, pais_id BIGINT, telefono STRING, saldo DOUBLE, segmento STRING,
  hash STRING,
  valido_desde TIMESTAMP, valido_hasta TIMESTAMP, es_actual BOOLEAN
) COMMENT 'Clientes con historial de cambios (SCD tipo 2)'
""")

# COMMAND ----------

ATRIBUTOS = ["nombre", "direccion", "pais_id", "telefono", "saldo", "segmento"]

entrada = spark.table("bronze.clientes_raw").filter(F.col("_carga") == carga)
leidos = entrada.count()

validos, rechazados = aplicar_reglas(entrada, REGLAS_CLIENTES)
a_rechazos(rechazados, "clientes", carga).write.mode("append").saveAsTable("silver.rechazos")
n_rechazados = rechazados.count()

n_validos = validos.count()
limpios = deduplicar(validos, ["cliente_id"], "_fecha_ingesta")
n_duplicados = n_validos - limpios.count()

limpios = (
    limpios.select("cliente_id", *ATRIBUTOS, "_fecha_ingesta")
    .withColumn("nombre", F.trim("nombre"))
    .withColumn("segmento", F.upper("segmento"))
    .withColumn("hash", hash_atributos(*ATRIBUTOS))
)
limpios.createOrReplaceTempView("clientes_entrada")
print(f"leidos={leidos} rechazados={n_rechazados} duplicados={n_duplicados}")

# COMMAND ----------

# MAGIC %md
# MAGIC Patrón SCD2 con un solo `MERGE`: las filas que cambian entran dos veces,
# MAGIC una con `merge_key` (para cerrar la versión actual) y otra con `merge_key = NULL` (para insertar la nueva).

# COMMAND ----------

resultado = spark.sql("""
MERGE INTO silver.clientes t
USING (
  SELECT e.cliente_id AS merge_key, e.* FROM clientes_entrada e
  UNION ALL
  SELECT NULL AS merge_key, e.*
  FROM clientes_entrada e
  JOIN silver.clientes c ON c.cliente_id = e.cliente_id AND c.es_actual AND c.hash <> e.hash
) s
ON t.cliente_id = s.merge_key AND t.es_actual
WHEN MATCHED AND t.hash <> s.hash THEN
  UPDATE SET t.es_actual = false, t.valido_hasta = s._fecha_ingesta
WHEN NOT MATCHED THEN
  INSERT (cliente_id, nombre, direccion, pais_id, telefono, saldo, segmento, hash, valido_desde, valido_hasta, es_actual)
  VALUES (s.cliente_id, s.nombre, s.direccion, s.pais_id, s.telefono, s.saldo, s.segmento, s.hash, s._fecha_ingesta, NULL, true)
""").first()
display(spark.createDataFrame([resultado]))

# COMMAND ----------

spark.createDataFrame(
    [("clientes", carga, leidos, n_rechazados, n_duplicados,
      int(resultado["num_inserted_rows"]), int(resultado["num_updated_rows"]))],
    "fuente string, carga string, leidos long, rechazados long, duplicados long, insertados long, actualizados long",
).withColumn("fecha", F.current_timestamp()).write.mode("append").saveAsTable("silver.metricas_calidad")

display(spark.sql("SELECT es_actual, count(*) filas FROM silver.clientes GROUP BY es_actual"))
