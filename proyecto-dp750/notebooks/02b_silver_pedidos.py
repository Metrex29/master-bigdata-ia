# Databricks notebook source
# MAGIC %md
# MAGIC # 02b · Silver pedidos (SCD tipo 1, carga incremental)
# MAGIC Reglas de calidad, deduplicación por `pedido_id` y `MERGE`: inserta los pedidos nuevos
# MAGIC y actualiza los que cambian de estado o importe. Si el pedido llega igual, no se toca.

# COMMAND ----------

dbutils.widgets.text("catalogo", "proyecto_dp750_carlos")
dbutils.widgets.text("carga", "carga_1")
catalogo = dbutils.widgets.get("catalogo")
carga = dbutils.widgets.get("carga")

import os, sys
sys.path.append(os.path.abspath("../src"))
from calidad import REGLAS_PEDIDOS, aplicar_reglas, deduplicar, a_rechazos
from pyspark.sql import functions as F

spark.sql(f"USE CATALOG {catalogo}")

# COMMAND ----------

spark.sql("""
CREATE TABLE IF NOT EXISTS silver.pedidos (
  pedido_id BIGINT NOT NULL, cliente_id BIGINT, estado STRING, importe DOUBLE,
  fecha_pedido DATE, prioridad STRING, empleado STRING,
  fecha_alta TIMESTAMP, fecha_actualizacion TIMESTAMP
) COMMENT 'Pedidos validados, un registro por pedido (SCD tipo 1)'
""")

# COMMAND ----------

entrada = spark.table("bronze.pedidos_raw").filter(F.col("_carga") == carga)
leidos = entrada.count()

validos, rechazados = aplicar_reglas(entrada, REGLAS_PEDIDOS)
a_rechazos(rechazados, "pedidos", carga).write.mode("append").saveAsTable("silver.rechazos")
n_rechazados = rechazados.count()

n_validos = validos.count()
limpios = deduplicar(validos, ["pedido_id"], "_fecha_ingesta")
n_duplicados = n_validos - limpios.count()

limpios = limpios.select(
    "pedido_id", "cliente_id", "estado", F.round("importe", 2).alias("importe"),
    "fecha_pedido", F.trim("prioridad").alias("prioridad"), "empleado", "_fecha_ingesta",
)
limpios.createOrReplaceTempView("pedidos_entrada")
print(f"leidos={leidos} rechazados={n_rechazados} duplicados={n_duplicados}")

# COMMAND ----------

resultado = spark.sql("""
MERGE INTO silver.pedidos t
USING pedidos_entrada s
ON t.pedido_id = s.pedido_id
WHEN MATCHED AND (t.estado <> s.estado OR t.importe <> s.importe OR t.prioridad <> s.prioridad) THEN
  UPDATE SET t.estado = s.estado, t.importe = s.importe, t.prioridad = s.prioridad,
             t.fecha_actualizacion = s._fecha_ingesta
WHEN NOT MATCHED THEN
  INSERT (pedido_id, cliente_id, estado, importe, fecha_pedido, prioridad, empleado, fecha_alta, fecha_actualizacion)
  VALUES (s.pedido_id, s.cliente_id, s.estado, s.importe, s.fecha_pedido, s.prioridad, s.empleado, s._fecha_ingesta, NULL)
""").first()
display(spark.createDataFrame([resultado]))

# COMMAND ----------

spark.createDataFrame(
    [("pedidos", carga, leidos, n_rechazados, n_duplicados,
      int(resultado["num_inserted_rows"]), int(resultado["num_updated_rows"]))],
    "fuente string, carga string, leidos long, rechazados long, duplicados long, insertados long, actualizados long",
).withColumn("fecha", F.current_timestamp()).write.mode("append").saveAsTable("silver.metricas_calidad")
