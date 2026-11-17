# Lab 09: Implement and Manage Data Quality Constraints in Unity Catalog

En este laboratorio somos data engineers de **ClearCover Insurance**, una aseguradora. Cada día llegan siniestros (*claims*) de las oficinas y de los brokers, y los datos vienen sucios: faltan identificadores, hay importes como texto o negativos, fechas mal escritas y, de vez en cuando, columnas nuevas que nadie avisó.

Construimos un **Lakeflow Spark Declarative Pipeline** que aplica reglas de calidad (*expectations*) en cada capa, para que los registros malos no lleguen a los informes.

El fichero del pipeline ya resuelto está en [09-implement-manage-data-quality-constraints.py](09-implement-manage-data-quality-constraints.py).

> ℹ️ **Nombre del catálogo:** los workspaces de Tajamar comparten el metastore de Unity Catalog, así que usamos `insurance_lab_carlos` en lugar de `insurance_lab` para no chocar con otros usuarios.

# Import the setup notebook

**Workspace > ⋮ > Import > URL**:

`https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/09-implement-manage-data-quality-constraints-unity-catalog.ipynb`

Abrimos el notebook y seleccionamos **Serverless**.

# Exercise 1: Set up the ClearCover Insurance Data Platform

Ejecutamos todas las celdas del notebook de arriba abajo. Crean:

| Objeto | Para qué |
|---|---|
| Catálogo `insurance_lab_carlos` | Espacio de nombres de la plataforma |
| Esquemas `bronze`, `silver` y `gold` | Capas medallion |
| Volumen `bronze.raw_files` | Zona de aterrizaje con `insurance_claims_raw.csv` |
| Tabla `bronze.claims_raw` | 20 siniestros en bruto |

![Catálogo, esquemas, volumen y tabla claims_raw](01-setup.png)

# Exercise 2: Explore Data Quality Issues

## Task 2.1: Query the raw claims table

```sql
SELECT *
FROM insurance_lab_carlos.bronze.claims_raw
ORDER BY claim_id NULLS LAST;
```

Localizamos al menos un ejemplo de cada problema:

| Problema | Ejemplo |
|---|---|
| Falta un identificador | Fila sin `claim_id` (POL-1006) y `CLM-019` sin `customer_id` |
| Fecha que no se puede convertir | `CLM-007` → `claim_date = 'not-a-date'` |
| Importe que no se puede convertir | `CLM-005` (vacío) y `CLM-008` (`N/A`) |
| Importe negativo | `CLM-009` (-500.00) y `CLM-014` (-900.00) |
| Estado no válido | `CLM-009` → `INVALID_STATUS` |

![claims_raw con los registros problemáticos](02-claims-raw.png)

## Task 2.2: Inspect the schema

```sql
DESCRIBE TABLE insurance_lab_carlos.bronze.claims_raw;
```

`claim_date` y `claim_amount` son `STRING` a propósito: en bronze guardamos los datos tal cual llegan y la conversión de tipos la hace el pipeline al pasar a silver.

![DESCRIBE de claims_raw](03-describe.png)

# Exercise 3: Nullability and Status Validation

## Task 3.0: Create the ETL pipeline and import the pipeline file

Importamos el fichero de partida desde **Workspace > ⋮ > Import > URL**:

`https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/09-implement-manage-data-quality-constraints.py`

Creamos la pipeline con la CLI de Databricks, con la misma configuración que pide el enunciado:

| Ajuste | Valor |
|---|---|
| Pipeline name | `ClearCover Claims Quality Pipeline` |
| Pipeline mode | Triggered (`continuous: false`) |
| Target catalog / schema | `insurance_lab_carlos` / `silver` |
| Compute | Serverless |
| Source code | `09-implement-manage-data-quality-constraints.py` |

```bash
databricks pipelines create -p dp750 --json '{
  "name": "ClearCover Claims Quality Pipeline",
  "serverless": true, "continuous": false,
  "catalog": "insurance_lab_carlos", "schema": "silver",
  "libraries": [{"file": {"path": "/Users/<usuario>/labs/09-implement-manage-data-quality-constraints.py"}}]
}'
```

![Configuración de la pipeline](04-pipeline-config.png)

## Task 3.1: Add nullability and status expectations

Hay tres tipos de expectation, según lo que queramos hacer con las filas que no cumplen la regla:

| Decorador | Qué hace |
|---|---|
| `@dp.expect` | Solo avisa: guarda la fila y registra la violación |
| `@dp.expect_or_drop` | Descarta la fila |
| `@dp.expect_or_fail` | Para el pipeline entero |

Los decoradores van entre `@dp.table(...)` y `def claims_validated():`:

```python
@dp.table(name='silver.claims_validated')
@dp.expect_or_drop('valid_claim_id',    'claim_id IS NOT NULL')
@dp.expect_or_drop('valid_customer_id', 'customer_id IS NOT NULL')
@dp.expect(        'valid_status',      "status IN ('OPEN', 'PENDING', 'CLOSED')")
@dp.expect_or_fail('valid_coverage',    'coverage_amount > 0')
def claims_validated():
    ...
```

# Exercise 4: Data Type Checks

## Task 4.1: Convert the columns inside claims_validated()

Convertimos `claim_date` a `DATE` y `claim_amount` a `DECIMAL(12,2)`. Si un valor no se puede convertir queda a `NULL`, y eso es lo que usamos después para descartarlo.

> ⚠️ El enunciado dice `col().cast()`, pero en Serverless está activo el **modo ANSI** y `cast` lanza un error si el valor no es válido (por ejemplo `'not-a-date'`) en vez de devolver `NULL`. Por eso usamos `try_cast`, que siempre devuelve `NULL` cuando falla (es lo que hace también la solución oficial).

```python
def claims_validated():
    '''Silver: validated insurance claims with full quality constraints applied.'''
    return (
        spark.readStream
        .table('insurance_lab_carlos.bronze.claims_raw')
        .withColumn('claim_date',   expr('try_cast(claim_date AS date)'))
        .withColumn('claim_amount', expr('try_cast(claim_amount AS decimal(12,2))'))
    )
```

Hay que añadir `expr` a los imports:

```python
from pyspark.sql.functions import expr, count, sum as spark_sum
```

## Task 4.2, 4.3 y 4.4: Drop invalid dates, amounts and negative amounts

Añadimos tres expectations más junto a las anteriores (el orden de los decoradores da igual, se evalúan todas en cada fila):

```python
@dp.expect_or_drop('valid_claim_date',    'claim_date IS NOT NULL')
@dp.expect_or_drop('valid_claim_amount',  'claim_amount IS NOT NULL')
@dp.expect_or_drop('non_negative_amount', 'claim_amount >= 0')
```

# Exercise 5: Handle Schema Drift with Rescued Data

## Task 5.1: Implement Auto Loader with rescue schema evolution mode

Con `schemaEvolutionMode = rescue`, si un broker manda columnas nuevas (por ejemplo `fraud_score`), el pipeline no se rompe: sus valores se guardan como JSON en la columna `_rescued_data`. Si el fichero tiene el esquema esperado, `_rescued_data` queda a `NULL`.

Sustituimos el `pass` por:

```python
@dp.table(name='silver.claims_rescued')
def claims_rescued():
    '''Silver: raw claims loaded via Auto Loader with rescue schema evolution.'''
    return (
        spark.readStream
        .format('cloudFiles')
        .option('cloudFiles.format',              'csv')
        .option('header',                         'true')
        .option('cloudFiles.schemaLocation',      '/Volumes/insurance_lab_carlos/bronze/raw_files/_schema')
        .option('cloudFiles.schemaEvolutionMode', 'rescue')
        .option('rescuedDataColumn',              '_rescued_data')
        .option('cloudFiles.inferColumnTypes',    'true')
        .load('/Volumes/insurance_lab_carlos/bronze/raw_files/')
    )
```

> ⚠️ En el fichero de partida, la tabla `gold.claims_summary` tiene el decorador `@dp.table(name='gold.claims_summary')` **repetido dos veces**. Hay que borrar uno; si no, el pipeline da error al definir la misma tabla dos veces.

![Fichero de la pipeline completo](05-pipeline-file.png)

# Exercise 6: Run and Monitor the Pipeline

## Task 6.1 y 6.2: Save and run the pipeline

Guardamos el fichero y pulsamos **Start**. En el grafo aparecen los tres datasets: `silver.claims_validated`, `silver.claims_rescued` y `gold.claims_summary`.

![Grafo de la pipeline: claims_rescued (20), claims_validated (13, con 7 descartados) y claims_summary (9)](09-pipeline-graph.png)

## Task 6.3: Monitor data quality metrics

Hacemos clic en el nodo `claims_validated` y abrimos la pestaña **Data quality**:

| Expectation | Acción | Filas que no cumplen |
|---|---|---|
| `valid_claim_id` | drop | 1 (la fila sin claim_id) |
| `valid_customer_id` | drop | 1 (`CLM-019`) |
| `valid_status` | warn | 1 (`CLM-009`, INVALID_STATUS) |
| `valid_coverage` | fail | 0 → el pipeline **no falla** (todos los `coverage_amount` son > 0) |
| `valid_claim_date` | drop | 1 (`CLM-007`) |
| `valid_claim_amount` | drop | 2 (`CLM-005` y `CLM-008`) |
| `non_negative_amount` | drop | 4 (`CLM-009` y `CLM-014`, negativos, y `CLM-005` y `CLM-008`) |

`non_negative_amount` cuenta 4 fallos y no 2: en `CLM-005` y `CLM-008` el importe es `NULL` tras el `try_cast`, y `NULL >= 0` no es verdadero, así que también la incumplen. Como cada fila se descarta una sola vez aunque falle varias reglas, en total se descartan 7 de las 20 filas y en silver quedan **13 siniestros válidos**. `CLM-009` genera el aviso de estado, pero además se descarta por tener importe negativo.

Las mismas métricas que muestra la pestaña **Data quality** las consultamos con `event_log()`:

![Métricas de cada expectation desde el event log](06-data-quality.png)

## Task 6.4: Query the output tables

```sql
-- Siniestros que pasan todas las validaciones (13)
SELECT COUNT(*) AS valid_claim_count
FROM insurance_lab_carlos.silver.claims_validated;

-- Tipos y estados en silver
SELECT claim_type, status, COUNT(*) AS count
FROM insurance_lab_carlos.silver.claims_validated
GROUP BY claim_type, status
ORDER BY claim_type, status;

-- Resumen gold
SELECT *
FROM insurance_lab_carlos.gold.claims_summary
ORDER BY claim_type, status;

-- ¿Auto Loader ha rescatado datos? (vacío: el CSV tiene el esquema esperado)
SELECT claim_id, _rescued_data
FROM insurance_lab_carlos.silver.claims_rescued
WHERE _rescued_data IS NOT NULL;
```

![claims_validated y resumen gold](07-resultados.png)

![claims_rescued: sin datos rescatados](08-rescued.png)

# Clean Up (Optional)

Borramos el pipeline desde **Jobs & Pipelines** y después el catálogo:

```sql
DROP CATALOG IF EXISTS insurance_lab_carlos CASCADE;
```
