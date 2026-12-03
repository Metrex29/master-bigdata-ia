# Databricks notebook source
# MAGIC %md
# MAGIC # 02b · Silver reseñas (SCD tipo 1, carga incremental)
# MAGIC Reglas de calidad, integridad referencial (el juego tiene que existir en `silver.juegos`),
# MAGIC deduplicación por `resena_id` y `MERGE`: inserta las reseñas nuevas y actualiza las que el usuario ha editado.
# MAGIC Si una reseña llega igual que estaba, no se toca.

# COMMAND ----------

dbutils.widgets.text("catalogo", "proyecto_dp750_steam")
dbutils.widgets.text("carga", "carga_1")
catalogo = dbutils.widgets.get("catalogo")
carga = dbutils.widgets.get("carga")

import os, sys
sys.path.append(os.path.abspath("../src"))
from calidad import REGLAS_RESENAS, aplicar_reglas, deduplicar, a_rechazos, guardar_carga
from pyspark.sql import functions as F

spark.sql(f"USE CATALOG {catalogo}")

# COMMAND ----------

spark.sql("""
CREATE TABLE IF NOT EXISTS silver.resenas (
  resena_id BIGINT NOT NULL, appid BIGINT, usuario_hash STRING, idioma STRING, recomendado BOOLEAN,
  horas_jugadas DOUBLE, horas_al_resenar DOUBLE, votos_utiles INT, votos_graciosos INT,
  fecha_creacion TIMESTAMP, fecha_actualizacion TIMESTAMP, compra_steam BOOLEAN, recibido_gratis BOOLEAN,
  acceso_anticipado BOOLEAN, longitud_resena INT,
  fecha_alta TIMESTAMP, fecha_modificacion TIMESTAMP
) COMMENT 'Reseñas de Steam validadas, una fila por reseña (SCD tipo 1)'
""")

# COMMAND ----------

entrada = spark.table("bronze.resenas_raw").filter(F.col("_carga") == carga).drop("_rescued_data")
leidos = entrada.count()

# Integridad referencial: se marca como columna para que cuente como una regla más
juegos = spark.table("silver.juegos").select("appid").distinct().withColumn("_juego_existe", F.lit(True))
entrada = entrada.join(F.broadcast(juegos), "appid", "left")
reglas = {**REGLAS_RESENAS, "juego_inexistente": "_juego_existe IS NOT NULL"}

validos, rechazados = aplicar_reglas(entrada, reglas)
guardar_carga(spark, a_rechazos(rechazados.drop("_juego_existe"), "resenas", carga), "silver.rechazos", "resenas", carga)
n_rechazados = rechazados.count()

n_validos = validos.count()
limpios = deduplicar(validos, ["resena_id"], "fecha_actualizacion")
n_duplicados = n_validos - limpios.count()

limpios = limpios.select(
    "resena_id", "appid", "usuario_hash", "idioma", "recomendado", "horas_jugadas", "horas_al_resenar",
    "votos_utiles", "votos_graciosos", "fecha_creacion", "fecha_actualizacion", "compra_steam",
    "recibido_gratis", "acceso_anticipado", F.col("longitud_resena").cast("int").alias("longitud_resena"),
    "_fecha_ingesta",
)
limpios.createOrReplaceTempView("resenas_entrada")
print(f"leidos={leidos} rechazados={n_rechazados} duplicados={n_duplicados}")

# COMMAND ----------

resultado = spark.sql("""
MERGE INTO silver.resenas t
USING resenas_entrada s
ON t.resena_id = s.resena_id
WHEN MATCHED AND s.fecha_actualizacion > t.fecha_actualizacion THEN
  UPDATE SET t.recomendado = s.recomendado, t.horas_jugadas = s.horas_jugadas,
             t.votos_utiles = s.votos_utiles, t.votos_graciosos = s.votos_graciosos,
             t.fecha_actualizacion = s.fecha_actualizacion, t.fecha_modificacion = s._fecha_ingesta
WHEN NOT MATCHED THEN
  INSERT (resena_id, appid, usuario_hash, idioma, recomendado, horas_jugadas, horas_al_resenar, votos_utiles,
          votos_graciosos, fecha_creacion, fecha_actualizacion, compra_steam, recibido_gratis, acceso_anticipado,
          longitud_resena, fecha_alta, fecha_modificacion)
  VALUES (s.resena_id, s.appid, s.usuario_hash, s.idioma, s.recomendado, s.horas_jugadas, s.horas_al_resenar,
          s.votos_utiles, s.votos_graciosos, s.fecha_creacion, s.fecha_actualizacion, s.compra_steam,
          s.recibido_gratis, s.acceso_anticipado, s.longitud_resena, s._fecha_ingesta, NULL)
""").first()
display(spark.createDataFrame([resultado]))

# COMMAND ----------

metricas = spark.createDataFrame(
    [("resenas", carga, leidos, n_rechazados, n_duplicados,
      int(resultado["num_inserted_rows"]), int(resultado["num_updated_rows"]))],
    "fuente string, carga string, leidos long, rechazados long, duplicados long, insertados long, actualizados long",
).withColumn("fecha", F.current_timestamp())
guardar_carga(spark, metricas, "silver.metricas_calidad", "resenas", carga)
