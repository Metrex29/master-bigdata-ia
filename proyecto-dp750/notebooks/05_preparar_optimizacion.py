# Databricks notebook source
# MAGIC %md
# MAGIC # 05 · Preparar la prueba de optimización
# MAGIC Copia las reseñas de `gold.fact_resenas` a `gold.resenas_opt` como llegarían de un proceso descuidado:
# MAGIC 400 ficheros pequeños, con las fechas mezcladas y sin clustering. Así cualquier filtro por fecha
# MAGIC tiene que leer todos los ficheros. Las consultas de antes y después están en `sql/04_optimizacion.sql`.

# COMMAND ----------

dbutils.widgets.text("catalogo", "proyecto_dp750_steam")
catalogo = dbutils.widgets.get("catalogo")

(
    spark.table(f"{catalogo}.gold.fact_resenas")
    .repartition(400)  # reparto aleatorio: cada fichero tiene reseñas de todos los años
    .write.mode("overwrite")
    .option("overwriteSchema", "true")
    .saveAsTable(f"{catalogo}.gold.resenas_opt")
)

display(spark.sql(f"DESCRIBE DETAIL {catalogo}.gold.resenas_opt").select("numFiles", "sizeInBytes", "clusteringColumns"))
