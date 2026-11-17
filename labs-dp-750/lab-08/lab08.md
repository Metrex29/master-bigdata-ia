# Lab 08: Cleanse, transform, and load data into Unity Catalog

En este lab trabajamos con los datos de Pristine Properties, una inmobiliaria de Países Bajos. Los datos que llegan de las oficinas vienen bastante mal: precios sin precisión, anuncios repetidos, nulos y unas estadísticas en formato ancho. Primero los perfilamos para ver qué hay, después elegimos bien los tipos, quitamos duplicados y nulos, hacemos algunos joins y terminamos con pivot y unpivot.

Igual que en los otros labs, el catálogo lleva mi nombre: `realestate_lab_carlos`.

# Import the lab notebook

Importamos el notebook en nuestra carpeta de labs desde **Workspace > ⋮ > Import > URL**:

`https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/08-cleanse-transform-load-data-into-unity-catalog.ipynb`

Abrimos el notebook y seleccionamos **Serverless**.

# Exercise 1: Set up the Pristine Properties Platform

Ejecutamos las tres celdas de preparación:

1. Crean el catálogo `realestate_lab_carlos` con los esquemas `bronze` y `silver` y el volumen `bronze.raw_files`.
2. Escriben 4 CSV en el volumen: `property_listings.csv` (33 anuncios con duplicados y nulos a propósito), `real_estate_agents.csv` (8 agentes), `property_sales.csv` (3 ventas) y `market_stats_wide.csv` (precios medios por mes, en formato ancho).
3. Cargan los 4 CSV como tablas Delta en bronze: `listings`, `agents`, `sales` y `market_stats`.

![alt text](01-bronze.png)

# Exercise 2: Profile the Listings Data

## Task 1: Compute table statistics

`ANALYZE TABLE` calcula estadísticas (mínimo, máximo, nulos, valores distintos...) que el optimizador usa para elegir mejores planes de ejecución:

```sql
%sql
ANALYZE TABLE realestate_lab_carlos.bronze.listings COMPUTE STATISTICS FOR ALL COLUMNS;
```

```sql
%sql
DESCRIBE TABLE EXTENDED realestate_lab_carlos.bronze.listings;
```

![alt text](02-analyze.png)

## Task 2: Generate summary statistics using PySpark

```python
df = spark.table("realestate_lab_carlos.bronze.listings")
df.describe().show()
```

`describe()` da count, mean, stddev, min y max de cada columna. En el `count` ya se ve que `bedrooms`, `bathrooms`, `list_price` y `status` tienen menos de 33 valores, es decir, que hay nulos.

![alt text](03-describe.png)

## Non-notebook task: Create a data profile in Catalog Explorer

En **Catalog > realestate_lab_carlos > bronze > listings > Quality > Enable**, en la tarjeta **Data profiling** pulsamos **Configure**, elegimos **Profile type: Snapshot** y **Create**. Después abrimos el dashboard con **View dashboard** y le damos a **Refresh**.

En el dashboard revisamos los nulos por columna, los valores distintos y la distribución de `list_price`.

![alt text](15-data-quality.png)

En mi workspace, al darle a **Enable** se activa primero la **Anomaly detection**, que se queda en *Training in progress* (Databricks dice que puede tardar días o hasta 2 semanas), y el **Data profiling** sale como *Disabled*, así que el dashboard no se llega a generar. Los nulos, valores distintos, mínimos y máximos ya los tenemos de antes con `ANALYZE TABLE` y `describe()`.

# Exercise 3: Choosing the Right Data Types

## Task 1: DECIMAL vs DOUBLE for property prices

Primero ejecutamos la celda que demuestra el problema: con `DOUBLE`, `0.1 + 0.2 = 0.3` da **FALSE** (error de redondeo binario), y con `DECIMAL` da **TRUE**. Para precios usamos siempre `DECIMAL`.

Creamos la tabla silver con los tipos correctos:

```sql
%sql
CREATE OR REPLACE TABLE realestate_lab_carlos.silver.listings_typed AS
SELECT
    CAST(listing_id   AS INT)           AS listing_id,
    property_id,
    CAST(agent_id     AS INT)           AS agent_id,
    city,
    property_type,
    CAST(bedrooms     AS INT)           AS bedrooms,
    CAST(bathrooms    AS DOUBLE)        AS bathrooms,
    CAST(list_price   AS DECIMAL(12,2)) AS list_price,
    CAST(sqm          AS INT)           AS sqm,
    CAST(listing_date AS DATE)          AS listing_date,
    CAST(last_updated AS TIMESTAMP)     AS last_updated,
    status
FROM realestate_lab_carlos.bronze.listings;

SELECT * FROM realestate_lab_carlos.silver.listings_typed LIMIT 5;
```

![alt text](04-decimal.png)

## Task 2: TIMESTAMP vs TIMESTAMP_NTZ for viewing appointments

- `TIMESTAMP`: se guarda en UTC y se muestra convertido a la zona horaria de la sesión. Sirve para eventos globales.
- `TIMESTAMP_NTZ` (*no time zone*): se guarda tal cual, sin conversión. Sirve para citas locales, como una visita a un piso a las 9:00.

Ejecutamos la celda que crea la vista `viewing_appointments` y cambia la zona a `America/New_York`: la columna `TIMESTAMP` cambia de hora y la `TIMESTAMP_NTZ` se queda igual. Al terminar volvemos a UTC:

```sql
%sql
SET TIME ZONE 'UTC';
```

![alt text](05-timestamp-ntz.png)

## Task 3: Complex types, ARRAY, MAP, and STRUCT

3a. Creamos una vista temporal con los tres tipos complejos:

```sql
%sql
CREATE OR REPLACE TEMP VIEW listings_enriched AS
SELECT *
FROM VALUES
  ('PROP-001',
   ARRAY('Parking', 'Balcony', 'Storage'),
   MAP('energy_label', 'B', 'heating', 'central'),
   STRUCT('Keizersgracht 45' AS street, 'Amsterdam' AS city, '1017 DK' AS postal_code)),
  ('PROP-002',
   ARRAY('Garden', 'Garage', 'Shed'),
   MAP('energy_label', 'C', 'heating', 'gas'),
   STRUCT('Blaak 22' AS street, 'Rotterdam' AS city, '3011 TA' AS postal_code)),
  ('PROP-004',
   ARRAY('Pool', 'Sauna', 'Home Cinema', 'Parking'),
   MAP('energy_label', 'A', 'heating', 'heat_pump'),
   STRUCT('Wilhelminapark 8' AS street, 'Utrecht' AS city, '3581 MK' AS postal_code))
AS t(property_id, amenities, features, address);

SELECT * FROM listings_enriched;
```

3b. Accedemos a cada tipo: el `ARRAY` por posición (empieza en 0), el `MAP` por clave y el `STRUCT` con un punto:

```sql
%sql
SELECT
    property_id,
    amenities[0]             AS primary_amenity,
    features['energy_label'] AS energy_label,
    address.city             AS address_city
FROM listings_enriched;
```

![alt text](06-tipos-complejos.png)

# Exercise 4: Handling Duplicates and Missing Values

## Task 1: Identify duplicate property listings

```sql
%sql
SELECT
    property_id,
    COUNT(*) AS occurrence_count
FROM realestate_lab_carlos.bronze.listings
GROUP BY property_id
HAVING COUNT(*) > 1
ORDER BY occurrence_count DESC;
```

Salen 3 propiedades repetidas: `PROP-001`, `PROP-002` y `PROP-003` (se volvieron a publicar con otro precio).

![alt text](07-duplicados.png)

## Task 2: Keep the most recently updated listing per property

`ROW_NUMBER()` numera las filas de cada propiedad de la más reciente a la más antigua, y `QUALIFY` se queda solo con la número 1 (sin necesidad de subconsulta):

```sql
%sql
SELECT *
FROM realestate_lab_carlos.bronze.listings
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY property_id
    ORDER BY last_updated DESC
) = 1
ORDER BY property_id;
```

Quedan 30 filas, una por propiedad.

## Task 3: Deduplicate using PySpark

```python
from pyspark.sql.functions import col

df = spark.table("realestate_lab_carlos.bronze.listings")
print(f"Count before deduplication: {df.count()}")

df_deduped = (
    df
    .orderBy(col("last_updated").desc())
    .dropDuplicates(["property_id"])
)

print(f"Count after deduplication:  {df_deduped.count()}")
display(df_deduped)
```

Pasamos de 33 a 30 filas.

Cuidado con esto: como Spark trabaja en paralelo, `dropDuplicates` después de un `orderBy` no siempre se queda con la primera fila ordenada. Si es para algo serio es mejor usar la ventana con `ROW_NUMBER()` de la Task 2.

![alt text](08-dropduplicates.png)

## Task 4: Handle null and missing values

Aplicamos las reglas: borrar las filas sin precio (son anuncios retirados) y rellenar el resto de nulos con valores por defecto:

```python
df = spark.table("realestate_lab_carlos.bronze.listings")

df_clean = df.dropna(subset=["list_price"])

df_clean = df_clean.fillna({
    "bedrooms": 0,
    "bathrooms": 1.0,
    "status": "Unknown"
})

print(f"Original count:  {df.count()}")
print(f"Cleaned count:   {df_clean.count()}")
display(df_clean)
```

Pasamos de 33 a 31 filas (se van `PROP-023` y `PROP-029`, que no tenían precio).

![alt text](09-nulos.png)

# Exercise 5: Joining Listings with Agents and Sales Data

## Task 1: Inner join listings with agents

```python
listings_df = spark.table("realestate_lab_carlos.bronze.listings")
agents_df   = spark.table("realestate_lab_carlos.bronze.agents")

result = (
    listings_df.alias("l")
    .join(agents_df.alias("a"), on="agent_id", how="inner")
    .select("l.listing_id", "l.property_id", "l.city", "l.list_price",
            "a.agent_name", "a.agency")
)

display(result)
```

![alt text](10-join-agentes.png)

## Task 2: Find agents with no listings

Con un *left join* desde agentes, los que no tienen anuncios se quedan con `listing_id` a nulo:

```python
result = (
    agents_df.alias("a")
    .join(listings_df.alias("l"), on="agent_id", how="left")
    .filter("l.listing_id IS NULL")
    .select("a.agent_id", "a.agent_name", "a.agency")
)

display(result)
```

Sale un solo agente: 108 – Robert Mulder (Canal Ring Realty).

![alt text](11-agentes-sin-anuncios.png)

## Task 3: Find unsold listings

```python
from pyspark.sql.functions import col

sales_df = spark.table("realestate_lab_carlos.bronze.sales")

result = (
    listings_df.alias("l")
    .join(sales_df.alias("s"), on="property_id", how="left")
    .filter(col("s.sale_id").isNull())
    .select("l.listing_id", "l.property_id", "l.city",
            "l.property_type", "l.list_price", "l.listing_date")
)

display(result)
```

Salen todos los anuncios menos los de `PROP-005`, `PROP-011` y `PROP-016`, que son los vendidos.

![alt text](12-sin-vender.png)

# Exercise 6: Pivot and Unpivot Market Statistics

## Task 1: Pivot listing counts by property type

`PIVOT` convierte los valores de una columna en columnas nuevas. Contamos los anuncios activos por ciudad, con una columna por tipo de vivienda:

```sql
%sql
SELECT city, Apartment, House, Studio, Villa
FROM (
    SELECT city, property_type
    FROM realestate_lab_carlos.bronze.listings
    WHERE status = 'Active'
)
PIVOT (
    COUNT(*)
    FOR property_type IN ('Apartment' AS Apartment, 'House' AS House,
                          'Studio' AS Studio, 'Villa' AS Villa)
)
ORDER BY city;
```

![alt text](13-pivot.png)

## Task 2: Unpivot the monthly market statistics

`UNPIVOT` hace lo contrario: pasamos las 12 columnas de meses a filas (formato largo: `city`, `month`, `avg_price`), que es mucho más cómodo para analizar tendencias:

```sql
%sql
SELECT *
FROM realestate_lab_carlos.bronze.market_stats
UNPIVOT (
    avg_price FOR month IN (
        Jan, Feb, Mar, Apr, May, Jun,
        Jul, Aug, Sep, Oct, Nov, Dec
    )
)
ORDER BY city, month;
```

Pasamos de 7 filas × 13 columnas a 84 filas × 3 columnas.

![alt text](14-unpivot.png)

# Clean up (optional)

```sql
%sql
DROP CATALOG IF EXISTS realestate_lab_carlos CASCADE;
```
