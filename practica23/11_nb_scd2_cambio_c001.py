# Resultado esperado: C001 pasa a Zaragoza en LH_Silver.dim_cliente_src
from pyspark.sql import functions as F
df = spark.read.table("dim_cliente_src")
df = df.withColumn("City", F.when(F.col("CustomerCode") == "C001", F.lit("Zaragoza"))
                            .otherwise(F.col("City")))
df.write.mode("overwrite").format("delta").saveAsTable("dim_cliente_src")
print("Cliente C001 movido a Zaragoza")
