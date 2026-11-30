# Databricks notebook source
# MAGIC %md
# MAGIC # 05 · Preparar la prueba de optimización
# MAGIC Copia las 30 M líneas de pedido de `samples.tpch.lineitem` a `gold.lineas_pedido`
# MAGIC como llegarían de un proceso descuidado: 400 ficheros pequeños, con las fechas mezcladas
# MAGIC y sin clustering. Así cualquier filtro por fecha tiene que leer todos los ficheros.
# MAGIC Las consultas de antes y después están en `sql/04_optimizacion.sql`.

# COMMAND ----------

dbutils.widgets.text("catalogo", "proyecto_dp750_carlos")
catalogo = dbutils.widgets.get("catalogo")

from pyspark.sql import functions as F

(
    spark.table("samples.tpch.lineitem")
    .repartition(400)  # reparto aleatorio: cada fichero tiene fechas de todos los años
    .write.mode("overwrite")
    .option("overwriteSchema", "true")
    .saveAsTable(f"{catalogo}.gold.lineas_pedido")
)

display(spark.sql(f"DESCRIBE DETAIL {catalogo}.gold.lineas_pedido").select("numFiles", "sizeInBytes", "clusteringColumns"))
