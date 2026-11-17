# Lab 05: Govern Unity Catalog Objects

En este laboratorio somos data engineers de **AutoSphere AG**, un fabricante de coches con una plataforma de vehículos conectados. El equipo de gobierno del dato pide tres cosas:

- **Retención**: la telemetría crece muy rápido y por el RGPD no podemos guardar historial de más.
- **Linaje**: saber de dónde sale cada tabla y qué depende de ella.
- **Auditoría**: poder consultar quién accedió a qué datos y cuándo.

Lo resolvemos con tags, propiedades de retención de Delta, `VACUUM`, el linaje de Catalog Explorer y las tablas de sistema `system.access.*`.

# Import the lab notebook

**Workspace > ⋮ > Import > URL**:

`https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/05-govern-unity-catalog-objects.ipynb`

Abrimos el notebook y seleccionamos **Serverless**.

# Exercise 1: Set Up the AutoSphere Data Platform

Ejecutamos las celdas de preparación. Crean el catálogo `automotive_catalog` (con el Storage Root del catálogo por defecto, como en los labs anteriores), el esquema `governance_lab` y dos tablas con comentarios:

- `customer_registrations`: un cliente por fila con su vehículo (incluye email y carnet de conducir, que son PII).
- `vehicle_telemetry`: eventos de telemetría, con comentarios en las columnas `speed_kmh` y `battery_level_pct`.

```sql
%sql
CREATE SCHEMA IF NOT EXISTS automotive_catalog.governance_lab
  COMMENT 'Governance lab schema for hands-on Unity Catalog exercises.';

CREATE TABLE IF NOT EXISTS automotive_catalog.governance_lab.vehicle_telemetry (
  event_id          BIGINT    COMMENT 'Unique telemetry event identifier',
  vehicle_id        STRING,
  event_time        TIMESTAMP,
  speed_kmh         INT       COMMENT 'Instantaneous vehicle speed in kilometres per hour',
  battery_level_pct INT       COMMENT 'State of charge as a percentage (0–100)',
  latitude          DOUBLE,
  longitude         DOUBLE,
  country           STRING
);
-- (+ CREATE TABLE customer_registrations AS SELECT ... y los INSERT de ejemplo)
```

> 📸 *Captura: tablas creadas en Catalog Explorer*

# Exercise 2: Tag Data Assets for Governance

Los tags sirven para clasificar los datos y encontrarlos después (por ejemplo, localizar todas las columnas con PII).

## Task 2.1: Add table-level tags

```sql
%sql
ALTER TABLE automotive_catalog.governance_lab.customer_registrations
SET TAGS ('domain' = 'customer', 'data_classification' = 'confidential');
```

## Task 2.2: Add column-level PII tags

```sql
%sql
ALTER TABLE automotive_catalog.governance_lab.customer_registrations
ALTER COLUMN email
SET TAGS ('pii' = 'email');

ALTER TABLE automotive_catalog.governance_lab.customer_registrations
ALTER COLUMN driver_license_no
SET TAGS ('pii' = 'driver_license');
```

## Task 2.3: Verify the tags

Consultamos el `information_schema` para ver las etiquetas de la tabla y de las columnas:

```sql
%sql
SELECT catalog_name, schema_name, table_name, tag_name, tag_value
FROM system.information_schema.table_tags
WHERE catalog_name = 'automotive_catalog'
  AND schema_name  = 'governance_lab'
  AND table_name   = 'customer_registrations';
```

```sql
%sql
SELECT catalog_name, schema_name, table_name, column_name, tag_name, tag_value
FROM system.information_schema.column_tags
WHERE catalog_name = 'automotive_catalog'
  AND schema_name  = 'governance_lab'
  AND table_name   = 'customer_registrations'
ORDER BY column_name, tag_name;
```

> 📸 *Captura: tags de tabla (domain, data_classification) y de columna (pii)*

# Exercise 3: Configure Data Retention

## Task 3.1: Configure retention properties

- `delta.logRetentionDuration`: cuánto tiempo se guarda el historial de versiones (time travel).
- `delta.deletedFileRetentionDuration`: cuánto tiempo se guardan los ficheros borrados antes de que `VACUUM` los pueda eliminar.

```sql
%sql
ALTER TABLE automotive_catalog.governance_lab.vehicle_telemetry
SET TBLPROPERTIES (
  'delta.logRetentionDuration'         = 'interval 14 days',
  'delta.deletedFileRetentionDuration' = 'interval 14 days'
);
```

## Task 3.2: Simulate a GDPR deletion request

Un cliente pide el derecho al olvido: borramos la telemetría del vehículo `VH-003`.

```sql
%sql
DELETE FROM automotive_catalog.governance_lab.vehicle_telemetry
WHERE vehicle_id = 'VH-003';

SELECT * FROM automotive_catalog.governance_lab.vehicle_telemetry
ORDER BY event_id;
```

Quedan 5 filas; la de `VH-003` ya no aparece.

> 📸 *Captura: tabla sin VH-003*

## Task 3.3: Run VACUUM to purge deleted data files

El `DELETE` solo marca los ficheros como no usados; los datos siguen físicamente en los Parquet antiguos hasta que pasamos `VACUUM`. En Serverless no se puede bajar del mínimo de 168 horas (7 días):

```sql
%sql
VACUUM automotive_catalog.governance_lab.vehicle_telemetry RETAIN 168 HOURS;
```

## Task 3.4: Enable predictive optimization

Con esto Databricks lanza automáticamente `OPTIMIZE` y `VACUUM` en las tablas del esquema, sin tener que programarlos:

```sql
%sql
ALTER SCHEMA automotive_catalog.governance_lab
ENABLE PREDICTIVE OPTIMIZATION;
```

# View data lineage in Catalog Explorer

Esta parte se hace desde la interfaz, no en el notebook.

## View table lineage

Vamos a **Catalog > automotive_catalog > governance_lab > vehicle_telemetry > Lineage > See Lineage Graph**. El grafo muestra qué notebooks escribieron en la tabla y qué depende de ella:

> 📸 *Captura: grafo de linaje de vehicle_telemetry*

## View column-level lineage

En el grafo seleccionamos una tabla y hacemos clic en una columna (por ejemplo `vehicle_id`) para ver de qué columnas de origen procede.

> 📸 *Captura: linaje a nivel de columna*

## View table history

En la pestaña **History** de `vehicle_telemetry` vemos cada operación (CREATE, WRITE, SET TBLPROPERTIES, DELETE, VACUUM...) con el usuario y la hora:

> 📸 *Captura: pestaña History*

# Exercise 4: Query Data Lineage Programmatically

## Task 4.1: Find recently accessed tables in your catalog

Unity Catalog guarda el linaje en la tabla de sistema `system.access.table_lineage`:

```sql
%sql
SELECT
  source_table_full_name,
  COUNT(DISTINCT event_id) AS event_count
FROM system.access.table_lineage
WHERE event_date > CURRENT_DATE() - INTERVAL 7 DAYS
  AND source_table_full_name LIKE 'automotive_catalog%'
GROUP BY source_table_full_name
ORDER BY event_count DESC;
```

> ℹ️ Las tablas de sistema se rellenan con algo de retraso; si sale vacío, hay que esperar unos minutos y repetir.

> 📸 *Captura: tablas más usadas del catálogo*

## Task 4.2: View the history of vehicle_telemetry

```sql
%sql
DESCRIBE HISTORY automotive_catalog.governance_lab.vehicle_telemetry;
```

Localizamos la versión con la operación `DELETE` y las de `VACUUM START` / `VACUUM END`.

> 📸 *Captura: DESCRIBE HISTORY con la operación DELETE*

# Exercise 5: Audit Logging

## Task 5.1: Find who accessed the customer_registrations table

```sql
%sql
SELECT
  user_identity.email AS user_email,
  action_name         AS access_type,
  event_time          AS access_time
FROM system.access.audit
WHERE request_params.full_name_arg = 'automotive_catalog.governance_lab.customer_registrations'
  AND action_name IN ('getTable', 'createTable', 'deleteTable')
  AND event_date > CURRENT_DATE() - INTERVAL 30 DAYS
ORDER BY event_time DESC;
```

> 📸 *Captura: accesos a customer_registrations*

## Task 5.2: Detect permission changes across your catalog

```sql
%sql
SELECT
  event_time,
  user_identity.email                AS changed_by,
  request_params.securable_type      AS object_type,
  request_params.securable_full_name AS object_name,
  request_params.changes             AS permission_changes
FROM system.access.audit
WHERE service_name = 'unityCatalog'
  AND action_name  = 'updatePermissions'
  AND request_params.securable_full_name LIKE 'automotive_catalog%'
  AND event_date > CURRENT_DATE() - INTERVAL 30 DAYS
ORDER BY event_time DESC;
```

Si no hemos hecho ningún `GRANT` sobre este catálogo, la consulta sale vacía (es lo esperado).

## Task 5.3: Summarise audit activity by user

```sql
%sql
SELECT
  user_identity.email AS user_email,
  COUNT(*)            AS total_events
FROM system.access.audit
WHERE service_name = 'unityCatalog'
  AND event_date > CURRENT_DATE() - INTERVAL 7 DAYS
GROUP BY user_identity.email
ORDER BY total_events DESC;
```

> 📸 *Captura: resumen de eventos por usuario*

# Clean up (optional)

```sql
%sql
DROP CATALOG IF EXISTS automotive_catalog CASCADE;
```
