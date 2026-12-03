# Databricks notebook source
# MAGIC %md
# MAGIC # 01 · Ingesta a bronze con Auto Loader
# MAGIC Lee los ficheros nuevos de `bronze.landing/<fuente>/` y los añade a `bronze.<fuente>_raw`.
# MAGIC El checkpoint recuerda qué ficheros ya se cargaron, así que una segunda ejecución solo trae lo nuevo.
# MAGIC Con `schemaEvolutionMode = rescue` las columnas que no esperamos van a `_rescued_data` en vez de romper la carga.

# COMMAND ----------

dbutils.widgets.text("catalogo", "proyecto_dp750_steam")
dbutils.widgets.text("carga", "carga_1")
catalogo = dbutils.widgets.get("catalogo")
carga = dbutils.widgets.get("carga")
landing = f"/Volumes/{catalogo}/bronze/landing"

# COMMAND ----------

from pyspark.sql import functions as F

FUENTES = {
    "juegos": {
        "formato": "csv",
        "opciones": {"header": "true", "multiLine": "true", "escape": '"'},
        "hints": (
            "appid BIGINT, nombre STRING, fecha_lanzamiento STRING, precio DOUBLE, desarrolladora STRING, "
            "editora STRING, generos STRING, positivas BIGINT, negativas BIGINT, propietarios STRING, "
            "pico_jugadores BIGINT, metacritic BIGINT, windows BOOLEAN, mac BOOLEAN, linux BOOLEAN"
        ),
    },
    "resenas": {"formato": "parquet", "opciones": {}, "hints": None},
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
