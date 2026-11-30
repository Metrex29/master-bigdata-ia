-- Seguridad y gobierno en Unity Catalog.
-- Se ejecuta después de la primera carga (las tablas gold tienen que existir).
USE CATALOG proyecto_dp750_carlos;

-- 1. Privilegios: los usuarios de la cuenta solo leen gold; bronze y silver quedan para el propietario.
GRANT USE CATALOG ON CATALOG proyecto_dp750_carlos TO `account users`;
GRANT USE SCHEMA, SELECT ON SCHEMA gold TO `account users`;
REVOKE ALL PRIVILEGES ON SCHEMA silver FROM `account users`;
REVOKE ALL PRIVILEGES ON SCHEMA bronze FROM `account users`;
SHOW GRANTS ON SCHEMA gold;
SHOW GRANTS ON SCHEMA silver;

-- 2. Máscara de columna: el teléfono solo se ve completo si se pertenece al grupo pii_lectores.
CREATE OR REPLACE FUNCTION gold.mascara_telefono(telefono STRING)
  RETURNS STRING
  COMMENT 'Enmascara el teléfono salvo para el grupo pii_lectores'
  RETURN CASE WHEN is_member('pii_lectores') THEN telefono
              ELSE concat('***-***-', right(telefono, 4)) END;

ALTER TABLE gold.dim_cliente ALTER COLUMN telefono SET MASK gold.mascara_telefono;

-- 3. Filtro de fila: quien no está en ventas_global solo ve los clientes de EUROPE.
CREATE OR REPLACE FUNCTION gold.filtro_region(region STRING)
  RETURNS BOOLEAN
  COMMENT 'ventas_global ve todo; el resto solo EUROPE'
  RETURN is_member('ventas_global') OR region = 'EUROPE';

ALTER TABLE gold.mart_top_clientes SET ROW FILTER gold.filtro_region ON (region);

-- Comprobación (sin pertenecer a ningún grupo): teléfono enmascarado y solo EUROPE
SELECT cliente_id, nombre, telefono FROM gold.dim_cliente ORDER BY cliente_id LIMIT 5;
SELECT region, count(*) AS filas FROM gold.mart_top_clientes GROUP BY region;
-- Después se crean los grupos de workspace con el usuario dentro y se repiten las dos consultas
-- (is_member tarda unos minutos en enterarse):
--   databricks groups create --json '{"displayName":"pii_lectores","members":[{"value":"<id usuario>"}]}'
--   databricks groups create --json '{"displayName":"ventas_global","members":[{"value":"<id usuario>"}]}'
-- Nota: estos grupos son de workspace; Unity Catalog no los acepta en GRANT, pero is_member() sí los reconoce.

-- 4. Metadatos: comentarios y etiquetas
COMMENT ON TABLE gold.fact_pedidos IS 'Hechos de pedidos: un registro por pedido con su envío. Fuente: silver.pedidos + silver.envios';
ALTER TABLE gold.fact_pedidos ALTER COLUMN importe COMMENT 'Importe total del pedido en USD';
ALTER TABLE gold.fact_pedidos ALTER COLUMN con_retraso COMMENT 'true si la entrega fue posterior a la fecha comprometida';
ALTER TABLE gold.dim_cliente ALTER COLUMN telefono COMMENT 'Teléfono de contacto (dato personal, enmascarado)';

ALTER TABLE gold.dim_cliente SET TAGS ('capa' = 'gold', 'dominio' = 'clientes', 'contiene_pii' = 'si');
ALTER TABLE gold.dim_cliente ALTER COLUMN telefono SET TAGS ('pii' = 'telefono');
ALTER TABLE gold.dim_cliente ALTER COLUMN direccion SET TAGS ('pii' = 'direccion');
ALTER TABLE gold.fact_pedidos SET TAGS ('capa' = 'gold', 'dominio' = 'ventas');
ALTER TABLE silver.clientes SET TAGS ('capa' = 'silver', 'dominio' = 'clientes', 'contiene_pii' = 'si');

-- Inventario de columnas con datos personales
SELECT catalog_name, schema_name, table_name, column_name, tag_value
FROM system.information_schema.column_tags
WHERE catalog_name = 'proyecto_dp750_carlos' AND tag_name = 'pii';

-- 5. Linaje: Catalog Explorer > gold.fact_pedidos > Linaje (capturas/25_linaje_fact_pedidos.png)
