# Lab 06: Design and implement data modeling with Azure Databricks

En este laboratorio somos data engineers de **Northbank Financial**, un banco de Reino Unido. Diseñamos el modelo de datos del lakehouse con estos requisitos:

- **Dimensión cliente con historia (SCD Tipo 2)**: los informes regulatorios tienen que mostrar el perfil del cliente *en el momento de la transacción*, no solo el actual.
- **Tabla de hechos de transacciones** organizada para filtrar rápido por cliente y fecha → **liquid clustering**.
- **Auditoría** de cualquier cambio en las transacciones → **Change Data Feed**.
- **Recuperar datos** modificados por error sin restaurar backups → **time travel** y `RESTORE`.

> ℹ️ **Nombre del catálogo:** los workspaces de Tajamar comparten el metastore de Unity Catalog, así que usamos `banking_lab_carlos` en lugar de `banking_lab` para no chocar con otros usuarios.

# Import the lab notebook

**Workspace > ⋮ > Import > URL**:

`https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/06-design-implement-data-modeling-unity-catalog.ipynb`

Abrimos el notebook y seleccionamos **Serverless**.

# Exercise 1: Create the Northbank Financial Data Model

## Task 1.1: Create the catalog and schema

```python
default_catalog = spark.catalog.currentCatalog()

storage_root = (
    spark.sql(f"DESCRIBE CATALOG EXTENDED {default_catalog}")
    .filter("info_name = 'Storage Root'")
    .select("info_value")
    .first()[0]
)

spark.sql(f"""
    CREATE CATALOG IF NOT EXISTS banking_lab_carlos
    MANAGED LOCATION '{storage_root}'
    COMMENT 'Northbank Financial lakehouse platform for customer analytics and regulatory reporting'
""")
```

```sql
%sql
CREATE SCHEMA IF NOT EXISTS banking_lab_carlos.silver
  COMMENT 'Cleansed and enriched banking data — customer dimensions and transaction facts';
```

## Task 1.2: Create the `dim_customer` SCD Type 2 table

En una SCD Tipo 2 no se sobrescriben los cambios: se cierra la versión antigua y se inserta una nueva. Por eso necesitamos:

- `customer_sk`: **clave subrogada** autoincremental, única por versión (`GENERATED ALWAYS AS IDENTITY`).
- `customer_id`: clave de negocio (se repite en cada versión del mismo cliente).
- `valid_from` / `valid_to` / `is_current`: el periodo en que la versión estuvo vigente.

```sql
%sql
CREATE TABLE IF NOT EXISTS banking_lab_carlos.silver.dim_customer (
    customer_sk  BIGINT GENERATED ALWAYS AS IDENTITY,
    customer_id  STRING NOT NULL,
    full_name    STRING,
    email        STRING,
    city         STRING,
    segment      STRING,
    account_type STRING,
    valid_from   TIMESTAMP NOT NULL,
    valid_to     TIMESTAMP NOT NULL,
    is_current   BOOLEAN
)
USING DELTA
CLUSTER BY (customer_id)
TBLPROPERTIES (
    delta.enableChangeDataFeed = true
);
```

## Task 1.3: Create the `fact_transactions` table

Hacemos clustering por `customer_id` y `transaction_date` porque son los filtros que más se usan. Para usar `DEFAULT` en una columna hay que activar la feature `allowColumnDefaults`:

```sql
%sql
CREATE TABLE IF NOT EXISTS banking_lab_carlos.silver.fact_transactions (
    transaction_id   STRING NOT NULL,
    account_id       STRING,
    customer_id      STRING,
    transaction_type STRING,
    amount           DECIMAL(15,2),
    currency         STRING DEFAULT 'GBP',
    transaction_date DATE,
    description      STRING
)
USING DELTA
CLUSTER BY (customer_id, transaction_date)
TBLPROPERTIES (
    delta.enableChangeDataFeed = true,
    delta.feature.allowColumnDefaults = 'supported'
);
```

# Explore managed vs. external tables in Catalog Explorer

Con las tablas ya creadas, vamos a **Catalog > banking_lab_carlos > silver > dim_customer > Details** y miramos el **Storage location**: lo gestiona Unity Catalog porque no indicamos ningún `LOCATION`, así que es una **tabla managed**. Repetimos con `fact_transactions` y vemos que aparece la información de **Clustering**.

Lo mismo que muestra la pestaña **Details** lo comprobamos con la CLI (`databricks tables get`):

![dim_customer: MANAGED, ubicación gestionada por UC y clustering por customer_id](00a-details-dim.png)
>
![fact_transactions: MANAGED y clustering por customer_id y transaction_date](00b-details-fact.png)

| | Managed table | External table |
|---|---|---|
| **Metadatos** | Unity Catalog | Unity Catalog |
| **Ficheros de datos** | Ubicación gestionada por UC | Ubicación que indicamos nosotros |
| **DROP TABLE** | Los ficheros se borran a los 8 días | Los ficheros se quedan |
| **Optimización automática** | Predictive optimization disponible | No disponible |

# Exercise 2: Implement SCD Type 2 for the Customer Dimension

## Task 2.1: Load the initial customer records

La celda ya crea el DataFrame con 8 clientes y les añade `valid_from = 2020-01-01`, `valid_to = 9999-12-31` e `is_current = true`. Solo falta escribirlo en la tabla:

```python
df_initial.write.mode("append").saveAsTable("banking_lab_carlos.silver.dim_customer")
print(f"Loaded {df_initial.count()} initial customer records.")
```

```sql
%sql
SELECT customer_sk, customer_id, full_name, city, segment, is_current
FROM banking_lab_carlos.silver.dim_customer
ORDER BY customer_sk;
```

![Carga inicial de 8 clientes](01-iniciales.png)

## Task 2.2: Load staging data with customer changes

Ejecutamos la celda que crea la vista temporal `staging_customers` con los cambios:

| Cliente | Cambio |
|---|---|
| C-1001 Emma Hartley | London → Oxford y pasa a Premium |
| C-1003 Sophia Chen | Edinburgh → London |
| C-1006 Liam Murray | Solo cambia el email |
| C-1009 Priya Singh | Cliente nuevo (Cardiff, Retail) |

## Task 2.3: Apply SCD Type 2: Step 1 — Close changed records

Primer paso: con un `MERGE` cerramos la versión actual de los clientes que han cambiado algún atributo. Solo tocamos `valid_to` e `is_current`, el resto de la fila se queda como estaba:

```sql
%sql
MERGE INTO banking_lab_carlos.silver.dim_customer AS target
USING staging_customers AS source
ON target.customer_id = source.customer_id
   AND target.is_current = true
WHEN MATCHED AND (
    target.city         <> source.city    OR
    target.segment      <> source.segment OR
    target.email        <> source.email   OR
    target.account_type <> source.account_type
) THEN UPDATE SET
    target.valid_to   = current_timestamp(),
    target.is_current = false;
```

Se actualizan 3 filas (C-1001, C-1003 y C-1006).

## Task 2.3: Apply SCD Type 2: Step 2 — Insert new versions and new customers

Segundo paso: insertamos una fila nueva para todo cliente del staging que **ya no tenga** una versión actual. Esto cubre a la vez los 3 clientes que acabamos de cerrar y al cliente nuevo C-1009:

```sql
%sql
INSERT INTO banking_lab_carlos.silver.dim_customer
    (customer_id, full_name, email, city, segment, account_type, valid_from, valid_to, is_current)
SELECT
    s.customer_id,
    s.full_name,
    s.email,
    s.city,
    s.segment,
    s.account_type,
    current_timestamp()             AS valid_from,
    TIMESTAMP '9999-12-31 00:00:00' AS valid_to,
    true                            AS is_current
FROM staging_customers s
WHERE NOT EXISTS (
    SELECT 1
    FROM banking_lab_carlos.silver.dim_customer d
    WHERE d.customer_id = s.customer_id
      AND d.is_current = true
);
```

Se insertan 4 filas.

## Task 2.4: Query the full version history of a customer

```sql
%sql
SELECT customer_sk, customer_id, full_name, city, segment, valid_from, valid_to, is_current
FROM banking_lab_carlos.silver.dim_customer
WHERE customer_id = 'C-1001'
ORDER BY valid_from ASC;
```

Salen dos versiones de Emma: London/Retail (cerrada) y Oxford/Premium (actual).

![Staging, MERGE e INSERT del SCD Tipo 2](02-scd2-merge.png)

![Las dos versiones de C-1001](03-historia-c1001.png)

## Task 2.5: Point-in-time customer lookup

Una versión estaba vigente en la fecha D si `valid_from <= D` y `valid_to > D`. Sacamos el perfil de los clientes a 15/06/2020:

```sql
%sql
SELECT customer_id, full_name, city, segment, account_type
FROM banking_lab_carlos.silver.dim_customer
WHERE valid_from <= TIMESTAMP '2020-06-15 00:00:00'
  AND valid_to   >  TIMESTAMP '2020-06-15 00:00:00'
ORDER BY customer_id;
```

Salen los 8 clientes originales tal como estaban (Emma en London, Sophia en Edinburgh y sin C-1009).

![Perfil de los clientes a 2020-06-15](04-point-in-time.png)

# Exercise 3: Change Data Feed & FCA Audit Trail

## Task 3.1: Load initial transactions

Ejecutamos la celda que inserta 10 transacciones en `fact_transactions`.

## Task 3.2: Simulate transaction corrections

Ejecutamos la celda con las dos correcciones: TXN-003 pasa de 250.00 a 275.50 y TXN-007 de 1500.00 a 1450.00.

## Task 3.3: Query the Change Data Feed to build an audit trail

`table_changes(tabla, versión_inicial)` devuelve cada cambio con tres columnas extra: el tipo de cambio, la versión y la fecha del commit:

```sql
%sql
SELECT
    transaction_id,
    amount,
    description,
    _change_type,
    _commit_version,
    _commit_timestamp
FROM table_changes('banking_lab_carlos.silver.fact_transactions', 0)
ORDER BY _commit_timestamp, transaction_id;
```

Vemos las 10 filas `insert` y, para cada `UPDATE`, dos filas: `update_preimage` (antes) y `update_postimage` (después).

![Change Data Feed completo](05-cdf.png)

## Task 3.4: Isolate corrected records for FCA reporting

```sql
%sql
SELECT
    transaction_id,
    amount,
    description,
    _change_type,
    _commit_timestamp
FROM table_changes('banking_lab_carlos.silver.fact_transactions', 0)
WHERE _change_type = 'update_postimage'
ORDER BY _commit_timestamp;
```

Resultado: TXN-003 con 275.50 y TXN-007 con 1450.00.

![Solo update_postimage](06-postimage.png)

# Exercise 4: Delta Lake Time Travel

## Task 4.1: Inspect the transaction history

```sql
%sql
DESCRIBE HISTORY banking_lab_carlos.silver.fact_transactions;
```

Versión 0 = CREATE TABLE, versión 1 = INSERT, versiones 2 y 3 = los dos UPDATE y versión 4 = un `OPTIMIZE` automático que lanza Databricks (no lo hacemos nosotros).

![DESCRIBE HISTORY de fact_transactions](07-history.png)

## Task 4.2: Query original transaction amounts before corrections

Con `VERSION AS OF` consultamos la tabla tal como estaba en una versión anterior:

```sql
%sql
SELECT transaction_id, amount, description
FROM banking_lab_carlos.silver.fact_transactions VERSION AS OF 1
WHERE transaction_id IN ('TXN-003', 'TXN-007');
```

Salen los importes originales: 250.00 y 1500.00.

## Task 4.3: Restore the table to its pre-correction state

Las correcciones eran un error, así que devolvemos la tabla a la versión 1:

```sql
%sql
RESTORE TABLE banking_lab_carlos.silver.fact_transactions TO VERSION AS OF 1;
```

```sql
%sql
SELECT transaction_id, amount, description
FROM banking_lab_carlos.silver.fact_transactions
WHERE transaction_id IN ('TXN-003', 'TXN-007');
-- TXN-003 = 250.00 'Grocery store', TXN-007 = 1500.00 'Business expense'
```

![VERSION AS OF 1](08-version-as-of.png)

![RESTORE y comprobación](09-restore.png)

El `RESTORE` no borra el historial: se añade como una versión nueva (la 5), así que también queda registrado.

# Clean up (optional)

```sql
%sql
DROP CATALOG IF EXISTS banking_lab_carlos CASCADE;
```
