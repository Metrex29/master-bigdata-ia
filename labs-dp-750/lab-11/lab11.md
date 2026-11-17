# Lab 11: Implement Lakeflow Jobs with Azure Databricks

En este laboratorio somos data engineers de **TelConnect**, una operadora de telecomunicaciones. Cada llamada, SMS o sesión de datos genera un **CDR** (*Call Detail Record*). Automatizamos el pipeline que procesa esos CDR con **Lakeflow Jobs**:

- Ejecutamos un notebook medallion (Bronze → Silver → Gold) parametrizado.
- Lo convertimos en un job con un parámetro dinámico `processing_date`.
- Añadimos una segunda tarea SQL dependiente.
- Probamos un trigger por **llegada de ficheros** y lo cambiamos por un **cron nocturno**.
- Configuramos **notificaciones**, **reintentos** y **timeout**.

# Part 1: Run the pipeline notebook

## Import the notebook

**Workspace > ⋮ > Import > URL**:

`https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/11-implement-lakeflow-jobs.ipynb`

Abrimos el notebook y seleccionamos **Serverless**. En este lab todas las celdas vienen hechas: las ejecutamos en orden y entendemos qué hace cada una, porque es lo que luego orquestamos.

## Exercise 1: Set Up the TelConnect Unity Catalog Structure

Primero se registra el widget del parámetro. Cuando lo ejecutamos a mano vale la fecha de hoy; dentro del job lo sobrescribe el parámetro del job:

```python
import datetime

dbutils.widgets.text("processing_date", str(datetime.date.today()), "Processing Date (YYYY-MM-DD)")
processing_date = dbutils.widgets.get("processing_date")
print(f"Processing date: {processing_date}")
```

Después se crean el catálogo `telconnect_lab` y los esquemas `bronze`, `silver` y `gold`.

## Exercise 2: Ingest Raw CDR Data (Bronze Layer)

Se crea el volumen `bronze.raw_uploads`, se descarga en él `telecom_cdrs.csv` desde el GitHub del curso, se lee con un esquema explícito y se guarda en bronze:

```python
raw_df.write.format("delta").mode("overwrite").saveAsTable("telconnect_lab.bronze.cdr_bronze")
```

> 📸 *Captura: CDR en bruto y recuento de la tabla bronze*

## Exercise 3: Clean and Validate CDR Data (Silver Layer)

Reglas de calidad:

| Problema | Regla |
|---|---|
| Duración negativa (CDR010) | Eliminar si `duration_seconds < 0` |
| VOICE/DATA sin destinatario (CDR007) | Eliminar si `callee_msisdn` es nulo |
| Llamadas VOICE completadas con duración 0 | Eliminar |
| `call_type` no válido | Quedarse solo con `VOICE`, `DATA` y `SMS` |

```python
from pyspark.sql.functions import col

silver_df = (
    bronze_df
    .filter(col("duration_seconds") >= 0)
    .filter(~((col("call_type").isin("VOICE", "DATA")) & col("callee_msisdn").isNull()))
    .filter(~((col("call_type") == "VOICE") & (col("call_status") == "COMPLETED") & (col("duration_seconds") == 0)))
    .filter(col("call_type").isin("VOICE", "DATA", "SMS"))
)

silver_df.write.format("delta").mode("overwrite").saveAsTable("telconnect_lab.silver.cdr_silver")
```

> 📸 *Captura: recuentos bronze/silver y registros descartados*

## Exercise 4: Aggregate Network Metrics (Gold Layer)

Por región y tipo de red calculamos: total de llamadas, completadas, % de llamadas cortadas, duración media de voz y MB de datos. Con `when()` dentro de cada agregación aplicamos la condición solo a las filas que toca:

```python
from pyspark.sql.functions import count, sum as spark_sum, avg, when, round as spark_round

gold_df = (
    silver_df
    .groupBy("region", "network_type")
    .agg(
        count("*").alias("total_calls"),
        count(when(col("call_status") == "COMPLETED", 1)).alias("completed_calls"),
        spark_round(count(when(col("call_status") == "DROPPED", 1)) * 100.0 / count("*"), 2).alias("drop_rate_pct"),
        spark_round(avg(when((col("call_type") == "VOICE") & (col("duration_seconds") > 0), col("duration_seconds"))), 1).alias("avg_voice_duration_sec"),
        spark_round(spark_sum(when(col("call_type") == "DATA", col("data_mb"))), 2).alias("total_data_mb"),
    )
    .orderBy("region", "network_type")
)

gold_df.write.format("delta").mode("overwrite").saveAsTable("telconnect_lab.gold.network_summary")
```

> 📸 *Captura: tabla gold network_summary*

## Exercise 5: Make the Notebook Job-Ready

El notebook publica el número de filas de gold como *task value* y termina con un JSON de estado:

```python
import json

gold_row_count = spark.table("telconnect_lab.gold.network_summary").count()
dbutils.jobs.taskValues.set(key="gold_row_count", value=gold_row_count)

result = json.dumps({"status": "success", "processing_date": processing_date, "gold_rows": gold_row_count})
dbutils.notebook.exit(result)
```

> 📸 *Captura: salida de notebook.exit con el JSON*

# Part 2: Orchestrate with Lakeflow Jobs

## Exercise 1: Create a Lakeflow Job with the CDR pipeline notebook

En **Jobs & Pipelines > Create job**:

- Nombre del job: `TelConnect CDR Pipeline`
- Tarea `process_cdrs`: tipo **Notebook**, source **Workspace**, nuestro notebook `11-implement-lakeflow-jobs`, compute **Serverless**.

En **Job details > Parameters > Add** creamos el parámetro del job:

| Key | Value |
|---|---|
| `processing_date` | `{{job.trigger.time.iso_date}}` |

`{{job.trigger.time.iso_date}}` es un valor dinámico: se sustituye por la fecha en que se lanza el job y llega al notebook por el widget `processing_date`.

Pulsamos **Run now** y comprobamos en **Runs** que termina bien.

> 📸 *Captura: job con la tarea process_cdrs y el parámetro processing_date*
>
> 📸 *Captura: primera ejecución Succeeded*

## Exercise 2: Add a downstream notification task

Las tareas de tipo **SQL query** solo pueden usar consultas guardadas, así que primero la creamos en el **SQL Editor** con un Serverless SQL warehouse:

```sql
SELECT region, network_type, total_calls, drop_rate_pct
FROM telconnect_lab.gold.network_summary
ORDER BY drop_rate_pct DESC;
```

La ejecutamos, la renombramos a `summarize_gold_query` y la guardamos.

> 📸 *Captura: consulta summarize_gold_query guardada*

Volvemos al job y con **+ Add task** debajo de `process_cdrs` creamos:

- Nombre: `summarize_gold`
- Tipo: **SQL query** → `summarize_gold_query`
- SQL warehouse: el Serverless
- Depends on: `process_cdrs`, con **Run if dependencies = All succeeded**

```
process_cdrs → summarize_gold
```

> 📸 *Captura: DAG con las dos tareas*

## Exercise 3: Configure a file arrival trigger

En **Schedules & Triggers > Add trigger**:

- **Trigger type**: File arrival
- **Storage location**: `/Volumes/telconnect_lab/bronze/raw_uploads/`
- **Advanced > Wait after last change**: `60` segundos (si llegan varios ficheros seguidos, se agrupan en una sola ejecución)

Así el job se lanza solo cada vez que llega un CDR nuevo al volumen, sin tener que estar comprobando cada X tiempo.

> 📸 *Captura: trigger File arrival configurado*

## Exercise 4: Replace the file arrival trigger with a nightly schedule

Operaciones quiere la tabla gold actualizada cada noche a las 02:00 (hora de Ámsterdam). Borramos el trigger de ficheros (**Delete**) y añadimos uno nuevo:

- **Trigger Status**: Active
- **Trigger type**: Scheduled
- **Schedule type**: Schedule (no Interval)
- **Show cron syntax**: `0 0 2 * * ?`
- **Time zone**: Europe/Amsterdam

El cron de Databricks (formato Quartz) tiene 6 campos: `segundo minuto hora día-del-mes mes día-de-la-semana`. `0 0 2 * * ?` significa "a las 02:00:00 todos los días"; el `?` indica que el día de la semana no importa.

> 📸 *Captura: Schedules & Triggers con solo el trigger programado a las 02:00 Europe/Amsterdam*

## Exercise 5: Configure failure notifications

### Job-level

**Job notifications > Edit notifications > Add notification**:

- **Email address**: nuestro email
- Evento **Failure**
- Opcional: **Duration warning** a los 30 minutos

### Task-level

En la tarea `process_cdrs`, **Notifications > Add**: mismo email, evento **Failure** y marcamos **Mute notifications until the last retry**, para que solo avise si fallan todos los reintentos.

> 📸 *Captura: notificaciones del job y de la tarea*

## Exercise 6: Configure automatic retries

En la tarea `process_cdrs`:

- **Retries**: 2 reintentos, cada 60 segundos (para errores puntuales de red o del almacenamiento).
- **Metric thresholds > Run duration**: Warning a los **20 minutos** y Timeout a los **30 minutos**.

El timeout hace que una tarea colgada falle de forma limpia y entren los reintentos, en vez de quedarse ejecutando indefinidamente.

> 📸 *Captura: Retries y Metric thresholds de process_cdrs*

## Exercise 7: Run and monitor the complete job

**Run now** y en la pestaña **Runs** abrimos la ejecución:

- Las dos tareas se ejecutan en orden: `process_cdrs` → `summarize_gold`.
- En `process_cdrs` vemos la salida de cada celda, el valor de `processing_date` que ha recibido y el task value `gold_row_count`.
- El estado final es **Succeeded**.

> 📸 *Captura: ejecución completa con las dos tareas en verde*
>
> 📸 *Captura: detalle de process_cdrs con processing_date y gold_row_count*

# Clean up (optional)

Borramos el job, la consulta guardada y el catálogo:

```sql
DROP CATALOG IF EXISTS telconnect_lab CASCADE;
```
