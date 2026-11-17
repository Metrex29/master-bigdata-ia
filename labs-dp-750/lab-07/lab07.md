# Lab 07: Ingest Data into Unity Catalog

En este laboratorio somos data engineers de **Solaris Energy**, una empresa de renovables con plantas solares en España y Alemania y aerogeneradores en Países Bajos y Dinamarca. Practicamos las cuatro formas principales de ingerir datos en Databricks:

| Exercise | Técnica |
|---|---|
| 1 | Crear catálogo, esquemas y volumen |
| 2 | Carga batch con DataFrames de PySpark (`spark.read` / `df.write`) |
| 3 | Carga con SQL: `COPY INTO` y `CREATE TABLE AS SELECT` |
| 4 | Ingesta continua con **Auto Loader** (`cloudFiles`) |

> ℹ️ **Nombre del catálogo:** los workspaces de Tajamar comparten el metastore de Unity Catalog, así que usamos `solaris_lab_carlos` en lugar de `solaris_lab` para no chocar con otros usuarios.

# Import the lab notebook

**Workspace > ⋮ > Import > URL**:

`https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/07-ingest-data-into-unity-catalog.ipynb`

Abrimos el notebook y seleccionamos **Serverless**.

# Exercise 1: Set up the Solaris Energy Data Platform

Ejecutamos las celdas de preparación, que crean el catálogo `solaris_lab_carlos` (con el Storage Root del catálogo por defecto), los esquemas y el volumen:

```sql
%sql
CREATE SCHEMA IF NOT EXISTS solaris_lab_carlos.bronze
  COMMENT 'Raw ingested data — unmodified, as received from field systems';

CREATE SCHEMA IF NOT EXISTS solaris_lab_carlos.silver
  COMMENT 'Cleansed and enriched data — ready for analytics and reporting';

CREATE VOLUME IF NOT EXISTS solaris_lab_carlos.bronze.raw_files
  COMMENT 'Landing zone for raw CSV files from SCADA systems and field sensors';
```

Después ejecutamos la celda que escribe en el volumen `solar_readings.csv` (35 lecturas de paneles) y `turbine_events.csv` (20 eventos de aerogeneradores).

![CSV escritos en el volumen](01-volumen.png)

# Exercise 2: Batch Ingestion with PySpark DataFrames

## Task 2.1: Read the solar readings CSV into a DataFrame

```python
df_solar = (
    spark.read
    .format("csv")
    .option("header", "true")
    .option("inferSchema", "true")
    .load("/Volumes/solaris_lab_carlos/bronze/raw_files/solar_readings.csv")
)
```

## Task 2.2: Inspect the schema and sample rows

Antes de guardar comprobamos que `inferSchema` ha detectado bien los tipos (`power_kw`, `irradiance_w_m2` y `temperature_c` tienen que ser numéricos):

```python
df_solar.printSchema()
display(df_solar)
```

![printSchema y muestra de datos (primeras 10 filas)](02-schema.png)

## Task 2.3: Write the DataFrame to a Delta table

Usamos `overwrite` porque es una carga inicial completa: si se vuelve a ejecutar, la tabla se reemplaza entera.

```python
df_solar.write.mode("overwrite").saveAsTable("solaris_lab_carlos.bronze.solar_readings")
print("✅ Solar readings written to solaris_lab_carlos.bronze.solar_readings")
```

## Task 2.4: Verify the ingested table

```sql
%sql
SELECT COUNT(*) AS total_readings FROM solaris_lab_carlos.bronze.solar_readings;   -- 35
```

```sql
%sql
SELECT reading_id, panel_id, reading_timestamp, power_kw, status
FROM solaris_lab_carlos.bronze.solar_readings
WHERE status = 'Fault'
ORDER BY reading_timestamp;   -- 3 filas: R004, R009, R014 (panel P-ES-004)
```

![35 lecturas y 3 averías del panel P-ES-004](03-recuento-faults.png)

# Exercise 3: SQL-Based Ingestion

## Task 3.1: Create the turbine events target table

`COPY INTO` necesita que la tabla de destino ya exista:

```sql
%sql
CREATE TABLE IF NOT EXISTS solaris_lab_carlos.bronze.turbine_events (
  event_id        STRING,
  turbine_id      STRING,
  site_id         STRING,
  event_timestamp TIMESTAMP,
  event_type      STRING,
  severity        STRING,
  description     STRING,
  resolved        BOOLEAN
)
USING DELTA
COMMENT 'Maintenance and alert events from wind turbines at Solaris Energy sites';
```

## Task 3.2: Load turbine events with COPY INTO

```sql
%sql
COPY INTO solaris_lab_carlos.bronze.turbine_events
FROM '/Volumes/solaris_lab_carlos/bronze/raw_files/turbine_events.csv'
FILEFORMAT = CSV
FORMAT_OPTIONS (
  'header' = 'true',
  'inferSchema' = 'true'
);
```

![COPY INTO: 20 filas insertadas](04-copy-into.png)

## Task 3.3: Verify idempotency

`COPY INTO` es **idempotente**: recuerda qué ficheros ya ha cargado y no los vuelve a cargar. Lo comprobamos contando, repitiendo el `COPY INTO` y volviendo a contar:

```sql
%sql
SELECT COUNT(*) AS event_count FROM solaris_lab_carlos.bronze.turbine_events;   -- 20
```

```sql
%sql
-- Mismo COPY INTO que en la Task 3.2
COPY INTO solaris_lab_carlos.bronze.turbine_events
FROM '/Volumes/solaris_lab_carlos/bronze/raw_files/turbine_events.csv'
FILEFORMAT = CSV
FORMAT_OPTIONS ('header' = 'true', 'inferSchema' = 'true');
```

```sql
%sql
SELECT COUNT(*) AS event_count FROM solaris_lab_carlos.bronze.turbine_events;   -- sigue en 20
```

La segunda ejecución devuelve `num_inserted_rows = 0`: no hay duplicados.

![Idempotencia de COPY INTO](05-idempotencia.png)

## Task 3.4: Build a silver summary table with CTAS

Con `CREATE TABLE AS SELECT` creamos y rellenamos la tabla en un solo paso. Usamos agregación condicional (`CASE WHEN` dentro de `SUM` y `COUNT`):

```sql
%sql
CREATE OR REPLACE TABLE solaris_lab_carlos.silver.daily_solar_production AS
SELECT
  DATE(reading_timestamp)                                              AS reading_date,
  site_id,
  ROUND(SUM(CASE WHEN status = 'Normal' THEN power_kw ELSE 0 END), 2) AS total_power_kw,
  ROUND(AVG(irradiance_w_m2), 1)                                      AS avg_irradiance,
  COUNT(CASE WHEN status = 'Fault' THEN 1 END)                        AS fault_count
FROM solaris_lab_carlos.bronze.solar_readings
GROUP BY reading_date, site_id
ORDER BY reading_date, site_id;
```

```sql
%sql
SELECT * FROM solaris_lab_carlos.silver.daily_solar_production
ORDER BY reading_date, site_id;
```

![CTAS: resumen diario por planta](06-ctas.png)

# Exercise 4: Continuous File Ingestion with Auto Loader

Ejecutamos la celda que crea tres ficheros (`wave_1.csv`, `wave_2.csv` y `wave_3.csv`, de 5 lecturas cada uno) en la carpeta `incoming/` del volumen. Simulan exportaciones del SCADA que llegan cada 15 minutos.

## Task 4.1: Configure the Auto Loader read stream

Auto Loader es el formato `cloudFiles` de `readStream`. En `schemaLocation` guarda el esquema que ha inferido para reutilizarlo en las siguientes ejecuciones:

```python
df_autoloader = (
    spark.readStream
    .format("cloudFiles")
    .option("cloudFiles.format", "csv")
    .option("cloudFiles.schemaLocation", "/Volumes/solaris_lab_carlos/bronze/raw_files/schema")
    .option("cloudFiles.inferColumnTypes", "true")
    .option("header", "true")
    .load("/Volumes/solaris_lab_carlos/bronze/raw_files/incoming/")
)
```

## Task 4.2: Write the stream to a Delta table

- `checkpointLocation`: aquí Auto Loader apunta qué ficheros ya ha procesado, para no repetirlos y poder retomar si se para.
- `trigger(availableNow=True)`: procesa todo lo que haya pendiente y se para (ideal para jobs programados).

```python
query = (
    df_autoloader.writeStream
    .option("checkpointLocation", "/Volumes/solaris_lab_carlos/bronze/raw_files/checkpoint")
    .trigger(availableNow=True)
    .toTable("solaris_lab_carlos.bronze.solar_readings_stream")
)

query.awaitTermination()
print("✅ Auto Loader stream completed")
```

## Task 4.3: Verify the Auto Loader ingestion

```sql
%sql
SELECT COUNT(*) AS total_rows FROM solaris_lab_carlos.bronze.solar_readings_stream;   -- 15
```

```sql
%sql
SELECT reading_id, site_id, panel_id, reading_timestamp, power_kw, status
FROM solaris_lab_carlos.bronze.solar_readings_stream
ORDER BY reading_timestamp, reading_id;
```

Si volvemos a ejecutar la celda de la Task 4.2 y contamos otra vez, siguen saliendo **15 filas**: gracias al checkpoint, cada fichero se procesa exactamente una vez.

![Ficheros incoming y stream de Auto Loader](07-autoloader.png)

![15 filas cargadas por Auto Loader](08-autoloader-filas.png)

Para comprobarlo añadimos una celda que repite el stream y cuenta otra vez:

```python
query = (
    df_autoloader.writeStream
    .option("checkpointLocation", "/Volumes/solaris_lab_carlos/bronze/raw_files/checkpoint")
    .trigger(availableNow=True)
    .toTable("solaris_lab_carlos.bronze.solar_readings_stream")
)
query.awaitTermination()
print("Filas tras repetir el stream:", spark.table("solaris_lab_carlos.bronze.solar_readings_stream").count())
```

![Stream repetido: siguen 15 filas](09-autoloader-repetido.png)

# Non-notebook exploration: Lakeflow Spark Declarative Pipelines (optional)

En **Jobs & Pipelines > Create > ETL pipeline** echamos un vistazo al editor de pipelines (antes Delta Live Tables): se elige el notebook o fichero SQL de origen, el catálogo y esquema de destino y el tipo de compute. Pulsamos **Cancel** sin crear nada (lo usaremos en el lab 10).


# Clean up (optional)

```sql
%sql
DROP CATALOG IF EXISTS solaris_lab_carlos CASCADE;
```
