# Lab 10: Design and implement data pipelines with Azure Databricks

En este laboratorio somos data engineers de **GlobStay**, un grupo hotelero con cinco hoteles. Cada noche se ejecuta un pipeline que ingiere las reservas, las limpia y calcula los ingresos para dirección. Lo construimos de principio a fin:

- **Arquitectura medallion** (Bronze → Silver → Gold) para las reservas.
- **Notebooks parametrizados** y reutilizables como tareas de un job.
- **Control de errores** para que cada tarea avise de cómo ha terminado.
- **Lakeflow Job** con dependencias, reintentos, notificaciones y una condición **If/else**.

# Part 1: Notebook exercises

## Import the notebook

**Workspace > ⋮ > Import > URL**:

`https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/10-design-implement-data-pipelines.ipynb`

Abrimos el notebook y seleccionamos **Serverless**.

# Exercise 1: Ingest Raw Booking Data (Bronze Layer)

Ejecutamos las celdas que crean el catálogo `hospitality_lab` con los esquemas `bronze`, `silver` y `gold` y el DataFrame `raw_df` con 16 reservas (con errores a propósito).

## Challenge: Write raw data to a Bronze table

```python
raw_df.write.mode("overwrite").saveAsTable("hospitality_lab.bronze.bookings_bronze")

count = spark.table("hospitality_lab.bronze.bookings_bronze").count()
print(f"✅ Bronze table created — {count} records")
spark.table("hospitality_lab.bronze.bookings_bronze").display()
```

> 📸 *Captura: tabla bronze con 16 registros*

# Exercise 2: Clean and Validate Booking Data (Silver Layer)

Reglas de limpieza:

| Problema | Dónde | Regla |
|---|---|---|
| Reserva duplicada | B001 aparece dos veces | Quedarse con una por `booking_id` |
| `room_type` nulo | B005 | Excluir |
| Fechas al revés | B006 (salida antes que entrada) | Excluir si `check_out_date <= check_in_date` |
| Precio no positivo | B007 (-50) y B012 (0) | Excluir si `rate_per_night <= 0` |

Los emails nulos (B004 y B015) se aceptan: no todas las reservas tienen email.

## Challenge: Create the Silver table

Convertimos las fechas a columnas auxiliares (`_cin`, `_cout`) para poder compararlas y las borramos al final:

```python
from pyspark.sql.functions import col, to_date, datediff

silver_df = (
    spark.table("hospitality_lab.bronze.bookings_bronze")
    .dropDuplicates(["booking_id"])
    .filter(col("room_type").isNotNull())
    .withColumn("_cin",  to_date(col("check_in_date")))
    .withColumn("_cout", to_date(col("check_out_date")))
    .filter(datediff(col("_cout"), col("_cin")) > 0)
    .filter(col("rate_per_night") > 0)
    .drop("_cin", "_cout")
)

silver_df.write.mode("overwrite").saveAsTable("hospitality_lab.silver.bookings_silver")

bronze_count = spark.table("hospitality_lab.bronze.bookings_bronze").count()
silver_count = spark.table("hospitality_lab.silver.bookings_silver").count()
print(f"Bronze records : {bronze_count}")
print(f"Silver records : {silver_count}  ({bronze_count - silver_count} removed)")
```

Pasamos de 16 a **11 registros** (se eliminan 5: el duplicado de B001, B005, B006, B007 y B012).

> 📸 *Captura: recuentos bronze/silver y tabla silver*

# Exercise 3: Build Analytics-Ready Data (Gold Layer)

## Challenge 3a: Property performance table

Noches = `DATEDIFF(salida, entrada)` e ingresos = noches × precio por noche. Solo contamos reservas confirmadas:

```python
spark.sql("""
CREATE OR REPLACE TABLE hospitality_lab.gold.property_performance AS
SELECT
    property_id,
    property_name,
    COUNT(*)                                                      AS confirmed_bookings,
    SUM(DATEDIFF(check_out_date, check_in_date))                  AS total_nights,
    SUM(DATEDIFF(check_out_date, check_in_date) * rate_per_night) AS total_revenue
FROM hospitality_lab.silver.bookings_silver
WHERE booking_status = 'confirmed'
GROUP BY property_id, property_name
ORDER BY total_revenue DESC
""")

spark.table("hospitality_lab.gold.property_performance").display()
```

> 📸 *Captura: ingresos por hotel*

## Challenge 3b: Booking channel performance table

```python
spark.sql("""
CREATE OR REPLACE TABLE hospitality_lab.gold.channel_performance AS
SELECT
    channel,
    COUNT(*)                                                                AS booking_count,
    SUM(DATEDIFF(check_out_date, check_in_date) * rate_per_night)           AS total_revenue,
    ROUND(AVG(DATEDIFF(check_out_date, check_in_date) * rate_per_night), 2) AS avg_revenue_per_booking
FROM hospitality_lab.silver.bookings_silver
WHERE booking_status = 'confirmed'
GROUP BY channel
ORDER BY total_revenue DESC
""")

spark.table("hospitality_lab.gold.channel_performance").display()
```

> 📸 *Captura: ingresos por canal (direct, ota, corporate)*

# Exercise 4: Error Handling in Pipeline Notebooks

## Challenge 4a: Implement safe table reading with try/except

Capturamos `PySparkException` y miramos el código de error con `getErrorClass()`. Si la tabla no existe devolvemos `None`; cualquier otro error lo relanzamos para no esconder fallos que no esperamos:

```python
from pyspark.errors import PySparkException

def safe_read_table(table_name):
    try:
        df = spark.table(table_name)
        count = df.count()
        print(f"✅ Read '{table_name}' — {count} records")
        return df
    except PySparkException as e:
        if e.getErrorClass() in ("TABLE_OR_VIEW_NOT_FOUND", "SCHEMA_NOT_FOUND"):
            print(f"❌ Table not found: '{table_name}' ({e.getErrorClass()})")
            return None
        raise

df_valid   = safe_read_table("hospitality_lab.silver.bookings_silver")
df_missing = safe_read_table("hospitality_lab.silver.nonexistent_table")
```

> 📸 *Captura: un ✅ para la tabla válida y un ❌ TABLE_OR_VIEW_NOT_FOUND*

## Challenge 4b: Signal task outcome with dbutils.notebook.exit()

`dbutils.notebook.exit()` termina el notebook y devuelve un mensaje que el job puede leer. Como para la ejecución en el acto, definimos la función pero dejamos la llamada comentada:

```python
def report_pipeline_outcome(table_name):
    try:
        count = spark.table(table_name).count()
        dbutils.notebook.exit(f"SUCCESS: Processed {count} records from {table_name}")
    except Exception as e:
        dbutils.notebook.exit(f"FAILED: {str(e)}")

# report_pipeline_outcome("hospitality_lab.silver.bookings_silver")
print("Function defined. Call it only as the final step in a job task notebook.")
```

# Exercise 5: Parameterized Notebook Tasks

- `dbutils.widgets`: parámetros que **entran** al notebook (el job los sobrescribe en *Parameters*).
- `dbutils.jobs.taskValues`: valores que una tarea **pasa** a las siguientes del mismo job.

## Challenge 5a: Add a runtime widget parameter

```python
dbutils.widgets.text("booking_status", "confirmed", "Booking Status Filter")
status_filter = dbutils.widgets.get("booking_status")

filtered_df = (
    spark.table("hospitality_lab.silver.bookings_silver")
    .filter(f"booking_status = '{status_filter}'")
)

print(f"Bookings with status '{status_filter}': {filtered_df.count()}")
filtered_df.display()
```

Arriba del notebook aparece el widget. Si escribimos `pending` en él, el filtro cambia sin tocar el código.

> 📸 *Captura: widget Booking Status Filter y resultado filtrado*

## Challenge 5b: Pass values to downstream tasks

```python
silver_df = spark.table("hospitality_lab.silver.bookings_silver")
record_count = silver_df.count()
properties = [row.property_id for row in silver_df.select("property_id").distinct().collect()]

dbutils.jobs.taskValues.set(key="silver_record_count",  value=record_count)
dbutils.jobs.taskValues.set(key="properties_processed", value=properties)

print("Task values set:")
print(f"  silver_record_count  = {record_count}")
print(f"  properties_processed = {properties}")
```

Fuera de un job, `taskValues` no hace nada y solo muestra un aviso (es lo esperado).

# Part 2: Orchestrate with Lakeflow Jobs

Para la demo usamos el mismo notebook tres veces con distintos parámetros (en un proyecto real habría un notebook por capa).

## Exercise: Create a multi-task pipeline job

En **Jobs & Pipelines > Create job** llamamos al job `GlobStay Booking Pipeline` y creamos tres tareas de tipo **Notebook**, con nuestro notebook y compute **Serverless**:

| Tarea | Depende de | Parámetros | Reintentos |
|---|---|---|---|
| `ingest_bronze` | – | – | – |
| `clean_silver` | `ingest_bronze` | `layer` = `silver` | 2 reintentos, cada 60 s |
| `aggregate_gold` | `clean_silver` | `layer` = `gold` | – |

El DAG queda en secuencia:

```
ingest_bronze → clean_silver → aggregate_gold
```

> 📸 *Captura: DAG con las tres tareas*

### Add failure notifications

En el panel derecho, **Job notifications > Edit notifications > Add notification > On failure** con nuestro email. Activamos **Mute notifications until the last retry** para no recibir un correo por cada reintento.

> 📸 *Captura: notificación On failure configurada*

### Run the job

**Run now** y en la pestaña **Runs** vemos cómo se ejecutan las tareas una detrás de otra. Haciendo clic en cada tarea vemos su salida, los logs y la duración.

> 📸 *Captura: ejecución terminada con las 3 tareas en verde*

## Exercise: Add a conditional task flow for data quality routing

Añadimos una bifurcación según la calidad de los datos:

1. Tarea `check_quality` (Notebook, mismo notebook), que depende de `clean_silver`.
2. Tarea `quality_gate` de tipo **If/else condition**, que depende de `check_quality`:

   | Campo | Valor |
   |---|---|
   | Condition | `{{tasks.check_quality.values.invalid_count}}` |
   | Operator | `>` |
   | Value | `5` |

3. Rama **true** → tarea `alert_data_issues`; rama **false** → tarea `proceed_gold`.

> 📸 *Captura: DAG con la condición quality_gate y sus dos ramas*

> ℹ️ Para que la condición funcione de verdad, `check_quality` tendría que publicar el valor con `dbutils.jobs.taskValues.set(key="invalid_count", value=...)`. Aquí es solo una demostración de cómo se configura.

### Discussion: try/except en el notebook vs If/else en el job

- **try/except dentro del notebook**: para errores técnicos que podemos resolver en el momento (una tabla que no existe, un valor por defecto). El job ni se entera.
- **If/else en el job**: para decisiones de negocio que cambian el flujo (si hay demasiados registros malos, avisar en lugar de seguir). Queda visible en el DAG y cada rama es una tarea con sus propios logs, reintentos y alertas.

Normalmente se combinan: el notebook controla sus errores y publica un resultado (`taskValues` o `notebook.exit`), y el job decide qué hacer con él.

# Clean up (optional)

Borramos el job desde **Jobs & Pipelines** y después el catálogo:

```sql
DROP CATALOG IF EXISTS hospitality_lab CASCADE;
```
