# Lab 04: Secure Unity Catalog Objects

En este laboratorio somos data engineers de **NorthMart Retail**, una cadena de supermercados con cuatro regiones (North, South, East y West). Resolvemos tres problemas de seguridad que plantea el equipo:

- Cada analista regional solo debe ver los clientes de su región → **row filter**.
- El email de los clientes es un dato personal (PII) y hay que ocultarlo → **column mask**.
- La API key de la plataforma de fidelización no puede estar escrita en el código → **Azure Key Vault + secret scope**.

# Import the lab notebook

**Workspace > ⋮ > Import > URL**:

`https://raw.githubusercontent.com/MicrosoftLearning/DP-750T00-Implement-Data-Engineering-Solutions-using-Azure-Databricks/refs/heads/main/Allfiles/04-secure-unity-catalog-objects.ipynb`

Abrimos el notebook y seleccionamos **Serverless**.

# Preparación previa

> ℹ️ **Nombre del catálogo:** los workspaces de Tajamar comparten el mismo metastore de Unity Catalog y los nombres de catálogo no se pueden repetir, así que usamos `retail_catalog_carlos` en lugar de `retail_catalog_carlos`.

## Create a Databricks group

En lugar de crearlo desde **Settings > Identity and access > Groups**, lo creamos con la CLI de Databricks y nos añadimos como miembro:

```bash
databricks groups create -p dp750 --json '{"displayName":"retail-analysts","members":[{"value":"<id-de-nuestro-usuario>"}]}'
```

![Grupo retail-analysts con nuestro usuario](01-grupo.png)

## Create an Azure Key Vault and a Databricks secret scope

Hacemos todo en **Azure Cloud Shell (Bash)** con el script [setup-keyvault.sh](setup-keyvault.sh), que:

1. Crea el Key Vault `kv-northmart-carlos` en `rg-dp750` (France Central, Standard, modelo **Vault access policy**).
2. Da permisos **Get/List** sobre secretos a nuestro usuario (y **Set** para poder crear el secreto) y **Get/List** a la aplicación *AzureDatabricks*, que es la que lee el Key Vault desde los notebooks.
3. Crea el secreto `loyalty-api-key` con el valor `NORTHMART-LOYALTY-2026-SECURE`.
4. Crea el secret scope `retail-kv-scope` enlazado al Key Vault (Vault URI + Resource ID) llamando a la API de Databricks; es lo mismo que hace la página `#secrets/createScope`.

```bash
az provider register --namespace Microsoft.KeyVault --wait && bash setup-keyvault.sh
```

> ⚠️ La primera vez falló con `MissingSubscriptionRegistration`: la suscripción de Azure for Students no tenía registrado el proveedor `Microsoft.KeyVault`. Por eso va el `az provider register` delante.

Comprobamos desde la CLI de Databricks que el scope apunta al Key Vault y que ve el secreto:

![Scope retail-kv-scope y secreto loyalty-api-key](02-keyvault-scope.png)

# Exercise 1: Access Control

## Task 1.1: Create the catalog, schema, and customers table

Creamos el catálogo `retail_catalog_carlos` (igual que en el lab 03, usando el Storage Root del catálogo por defecto):

```python
default_catalog = spark.catalog.currentCatalog()

storage_root = (
    spark.sql(f"DESCRIBE CATALOG EXTENDED {default_catalog}")
    .filter("info_name = 'Storage Root'")
    .select("info_value")
    .first()[0]
)

spark.sql(f"""
    CREATE CATALOG IF NOT EXISTS retail_catalog_carlos
    MANAGED LOCATION '{storage_root}'
    COMMENT 'Catalog for NorthMart Retail data assets'
""")
```

Y ejecutamos la celda que crea el esquema `security_lab` y la tabla `customers` con 6 clientes de ejemplo:

```sql
%sql
CREATE SCHEMA IF NOT EXISTS retail_catalog_carlos.security_lab
  COMMENT 'Schema used for the security lab exercises';

CREATE OR REPLACE TABLE retail_catalog_carlos.security_lab.customers AS
SELECT * FROM VALUES
  (1, 'Alice Johnson', 'alice@northmart.com', 'North', 5200.00, 'Standard'),
  (2, 'Bob Martinez',  'bob@northmart.com',   'South', 8100.00, 'Premium'),
  (3, 'Carol Lee',     'carol@northmart.com', 'North', 3400.00, 'Standard'),
  (4, 'David Chen',    'david@northmart.com', 'East',  7800.00, 'Premium'),
  (5, 'Eve Patel',     'eve@northmart.com',   'West',  6200.00, 'Standard'),
  (6, 'Frank Kim',     'frank@northmart.com', 'South', 4100.00, 'Standard')
  AS t(customer_id, customer_name, email, region, total_spend, tier);
```

## Task 1.2: Grant permissions to the retail-analysts group

En Unity Catalog los permisos van por niveles: para poder hacer `SELECT` sobre una tabla, el grupo necesita también `USE CATALOG` en el catálogo y `USE SCHEMA` en el esquema:

```sql
%sql
GRANT USE CATALOG ON CATALOG retail_catalog_carlos TO `retail-analysts`;
GRANT USE SCHEMA ON SCHEMA retail_catalog_carlos.security_lab TO `retail-analysts`;
GRANT SELECT ON TABLE retail_catalog_carlos.security_lab.customers TO `retail-analysts`;
```

## Task 1.3: Verify the granted permissions

```sql
%sql
SHOW GRANTS ON TABLE retail_catalog_carlos.security_lab.customers;
```

Debe aparecer `retail-analysts` con el privilegio `SELECT`.

![GRANT y SHOW GRANTS](03-grants.png)

# Exercise 2: Row Filtering

## Task 2.1: Create a row filter function

La función devuelve `TRUE` si la fila es de la región North **o** si quien consulta es nuestro usuario. Así simulamos un analista que solo ve su región, mientras que nosotros lo vemos todo.

> ⚠️ El email tiene que ser el del usuario con el que entramos en Databricks (lo vemos con `SELECT current_user()`).

```sql
%sql
CREATE OR REPLACE FUNCTION retail_catalog_carlos.security_lab.region_filter(region STRING)
RETURN region = 'North' OR current_user() = 'carlosraul.picon@tajamar365.com';
```

## Task 2.2: Apply the row filter to the customers table

```sql
%sql
ALTER TABLE retail_catalog_carlos.security_lab.customers
SET ROW FILTER retail_catalog_carlos.security_lab.region_filter ON (region);
```

## Task 2.3: Test the row filter

```sql
%sql
SELECT current_user();

SELECT * FROM retail_catalog_carlos.security_lab.customers;
```

Como somos el usuario privilegiado vemos las **6 filas**:

![Row filter con nuestro usuario: 6 filas](04-filtro-propio.png)

Para comprobar que el filtro funciona, cambiamos el email de la función por uno inventado, la volvemos a crear y repetimos la consulta. Ahora solo salen las **2 filas de North** (Alice y Carol):

![Row filter simulando otro usuario: 2 filas de North](05-filtro-otro-usuario.png)

## Task 2.4: Remove the row filter

```sql
%sql
ALTER TABLE retail_catalog_carlos.security_lab.customers DROP ROW FILTER;

SELECT * FROM retail_catalog_carlos.security_lab.customers;
```

Vuelven a salir las 6 filas para cualquier usuario.

# Exercise 3: Column Masking

## Task 3.1: Create a column mask function

La máscara devuelve el email real solo a nuestro usuario; al resto le muestra `***@***.com`:

```sql
%sql
CREATE OR REPLACE FUNCTION retail_catalog_carlos.security_lab.mask_email(email STRING)
RETURN CASE
  WHEN current_user() = 'carlosraul.picon@tajamar365.com' THEN email
  ELSE '***@***.com'
END;
```

## Task 3.2: Apply the column mask to the email column

```sql
%sql
ALTER TABLE retail_catalog_carlos.security_lab.customers
ALTER COLUMN email SET MASK retail_catalog_carlos.security_lab.mask_email;
```

## Task 3.3: Test the column mask

```sql
%sql
SELECT customer_id, customer_name, email, region
FROM retail_catalog_carlos.security_lab.customers;
```

Nosotros vemos los emails reales. Igual que antes, si cambiamos el email de la función por otro, veremos `***@***.com` en toda la columna:

![Column mask simulando otro usuario](06-mascara.png)

## Task 3.4: Remove the column mask

```sql
%sql
ALTER TABLE retail_catalog_carlos.security_lab.customers ALTER COLUMN email DROP MASK;

SELECT customer_id, customer_name, email, region
FROM retail_catalog_carlos.security_lab.customers;
```

# Exercise 4: Azure Key Vault Secrets

## Task 4.1: List available secrets in the scope

`dbutils.secrets.list` solo devuelve los **nombres** de los secretos, nunca su valor:

```python
secrets = dbutils.secrets.list("retail-kv-scope")
for s in secrets:
    print(s.key)
```

![Secretos del scope](07-secret-list.png)

## Task 4.2: Retrieve the API key securely in Python

```python
api_key = dbutils.secrets.get(scope="retail-kv-scope", key="loyalty-api-key")
print(api_key)  # sale [REDACTED]
```

Databricks oculta automáticamente el valor del secreto en la salida del notebook y muestra `[REDACTED]`.

## Task 4.3: Use the secret to simulate a connection string

```python
connection_string = f"https://loyalty.northmart.com/api?key={api_key}"
print(connection_string)  # la parte de la key sale como [REDACTED]
```

![Secreto redactado en Python](08-redacted.png)

## Task 4.4: Retrieve the secret using SQL

```sql
%sql
SELECT secret('retail-kv-scope', 'loyalty-api-key') AS loyalty_api_key;
```

En SQL el resultado también sale oculto.

![Secreto redactado en SQL](09-secret-sql.png)

# Cleanup

```sql
%sql
DROP CATALOG IF EXISTS retail_catalog_carlos CASCADE;
```

Y en Azure podemos borrar el Key Vault si ya no lo vamos a usar.
