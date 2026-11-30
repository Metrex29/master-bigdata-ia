# Databricks notebook source
# MAGIC %md
# MAGIC # 01 · Ingesta a bronze con Auto Loader
# MAGIC Lee los ficheros nuevos de `bronze.landing/<fuente>/` y los añade a `bronze.<fuente>_raw`.
# MAGIC El checkpoint recuerda qué ficheros ya se cargaron, así que una segunda ejecución solo trae lo nuevo.
# MAGIC Con `schemaEvolutionMode = rescue` las columnas que no esperamos van a `_rescued_data` en vez de romper la carga.

# COMMAND ----------

dbutils.widgets.text("catalogo", "proyecto_dp750_carlos")
dbutils.widgets.text("carga", "carga_1")
catalogo = dbutils.widgets.get("catalogo")
carga = dbutils.widgets.get("carga")
landing = f"/Volumes/{catalogo}/bronze/landing"

# COMMAND ----------

from pyspark.sql import functions as F

FUENTES = {
    "clientes": {
        "formato": "csv",
        "opciones": {"header": "true"},
        "hints": "cliente_id BIGINT, nombre STRING, direccion STRING, pais_id BIGINT, telefono STRING, saldo DOUBLE, segmento STRING",
    },
    "pedidos": {"formato": "parquet", "opciones": {}, "hints": None},
    "envios": {
        "formato": "json",
        "opciones": {},
        "hints": "pedido_id BIGINT, transportista STRING, fecha_envio DATE, fecha_compromiso DATE, fecha_entrega DATE, estado_envio STRING",
    },
}


def ingestar(fuente, cfg):
    reader = (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", cfg["formato"])
        .option("cloudFiles.schemaLocation", f"{landing}/_esquemas/{fuente}")
        .option("cloudFiles.inferColumnTypes", "true")
        .option("cloudFiles.schemaEvolutionMode", "rescue")
        .options(**cfg["opciones"])
    )
    if cfg["hints"]:
        reader = reader.option("cloudFiles.schemaHints", cfg["hints"])

    df = (
        reader.load(f"{landing}/{fuente}/")
        .withColumn("_archivo", F.col("_metadata.file_path"))
        .withColumn("_carga", F.regexp_extract("_metadata.file_path", r"/(carga_\d+)/", 1))
        .withColumn("_fecha_ingesta", F.current_timestamp())
    )
    q = (
        df.writeStream
        .option("checkpointLocation", f"{landing}/_checkpoints/{fuente}")
        .option("mergeSchema", "true")
        .trigger(availableNow=True)
        .toTable(f"{catalogo}.bronze.{fuente}_raw")
    )
    q.awaitTermination()


for fuente, cfg in FUENTES.items():
    ingestar(fuente, cfg)

# COMMAND ----------

# MAGIC %md
# MAGIC Filas por fuente y carga en bronze

# COMMAND ----------

resumen = None
for fuente in FUENTES:
    t = spark.table(f"{catalogo}.bronze.{fuente}_raw").groupBy("_carga").count().withColumn("fuente", F.lit(fuente))
    resumen = t if resumen is None else resumen.unionByName(t)
display(resumen.orderBy("fuente", "_carga"))
