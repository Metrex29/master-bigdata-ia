# Databricks notebook source
# MAGIC %md
# MAGIC # 02c · Silver envíos (SCD tipo 1)
# MAGIC Además de las reglas de calidad comprueba la integridad referencial: el pedido tiene que existir en `silver.pedidos`.
# MAGIC Un envío puede llegar primero "EN_TRANSITO" y después "ENTREGADO": el `MERGE` lo actualiza.

# COMMAND ----------

dbutils.widgets.text("catalogo", "proyecto_dp750_carlos")
dbutils.widgets.text("carga", "carga_1")
catalogo = dbutils.widgets.get("catalogo")
carga = dbutils.widgets.get("carga")

import os, sys
sys.path.append(os.path.abspath("../src"))
from calidad import REGLAS_ENVIOS, aplicar_reglas, deduplicar, a_rechazos
from pyspark.sql import functions as F

spark.sql(f"USE CATALOG {catalogo}")

# COMMAND ----------

spark.sql("""
CREATE TABLE IF NOT EXISTS silver.envios (
  pedido_id BIGINT NOT NULL, transportista STRING, fecha_envio DATE, fecha_compromiso DATE,
  fecha_entrega DATE, estado_envio STRING, dias_entrega INT, con_retraso BOOLEAN,
  fecha_actualizacion TIMESTAMP
) COMMENT 'Último estado conocido de cada envío (SCD tipo 1)'
""")

# COMMAND ----------

entrada = spark.table("bronze.envios_raw").filter(F.col("_carga") == carga)
leidos = entrada.count()

# Integridad referencial: se marca como columna para que cuente como una regla más
pedidos = spark.table("silver.pedidos").select("pedido_id", F.lit(True).alias("_pedido_existe"))
entrada = entrada.join(pedidos, "pedido_id", "left")
reglas = {**REGLAS_ENVIOS, "pedido_inexistente": "_pedido_existe IS NOT NULL"}

validos, rechazados = aplicar_reglas(entrada, reglas)
a_rechazos(rechazados.drop("_pedido_existe"), "envios", carga).write.mode("append").saveAsTable("silver.rechazos")
n_rechazados = rechazados.count()

n_validos = validos.count()
limpios = deduplicar(validos, ["pedido_id"], "_fecha_ingesta")
n_duplicados = n_validos - limpios.count()

limpios = (
    limpios.select("pedido_id", F.trim("transportista").alias("transportista"), "fecha_envio",
                   "fecha_compromiso", "fecha_entrega", "estado_envio", "_fecha_ingesta")
    .withColumn("dias_entrega", F.datediff("fecha_entrega", "fecha_envio"))
    .withColumn("con_retraso", F.col("fecha_entrega") > F.col("fecha_compromiso"))
)
limpios.createOrReplaceTempView("envios_entrada")
print(f"leidos={leidos} rechazados={n_rechazados} duplicados={n_duplicados}")

# COMMAND ----------

resultado = spark.sql("""
MERGE INTO silver.envios t
USING envios_entrada s
ON t.pedido_id = s.pedido_id
WHEN MATCHED AND (t.estado_envio <> s.estado_envio OR t.transportista <> s.transportista
                  OR NOT (t.fecha_entrega <=> s.fecha_entrega)) THEN
  UPDATE SET t.transportista = s.transportista, t.fecha_entrega = s.fecha_entrega,
             t.estado_envio = s.estado_envio, t.dias_entrega = s.dias_entrega,
             t.con_retraso = s.con_retraso, t.fecha_actualizacion = s._fecha_ingesta
WHEN NOT MATCHED THEN
  INSERT (pedido_id, transportista, fecha_envio, fecha_compromiso, fecha_entrega, estado_envio,
          dias_entrega, con_retraso, fecha_actualizacion)
  VALUES (s.pedido_id, s.transportista, s.fecha_envio, s.fecha_compromiso, s.fecha_entrega, s.estado_envio,
          s.dias_entrega, s.con_retraso, s._fecha_ingesta)
""").first()
display(spark.createDataFrame([resultado]))

# COMMAND ----------

spark.createDataFrame(
    [("envios", carga, leidos, n_rechazados, n_duplicados,
      int(resultado["num_inserted_rows"]), int(resultado["num_updated_rows"]))],
    "fuente string, carga string, leidos long, rechazados long, duplicados long, insertados long, actualizados long",
).withColumn("fecha", F.current_timestamp()).write.mode("append").saveAsTable("silver.metricas_calidad")
