-- Seguridad y gobierno en Unity Catalog.
-- Se ejecuta después de la primera carga (las tablas gold tienen que existir).
USE CATALOG proyecto_dp750_steam;

-- 1. Privilegios: los usuarios de la cuenta solo leen gold; bronze y silver quedan para el propietario.
GRANT USE CATALOG ON CATALOG proyecto_dp750_steam TO `account users`;
GRANT USE SCHEMA, SELECT ON SCHEMA gold TO `account users`;
REVOKE ALL PRIVILEGES ON SCHEMA silver FROM `account users`;
REVOKE ALL PRIVILEGES ON SCHEMA bronze FROM `account users`;
SHOW GRANTS ON SCHEMA gold;
SHOW GRANTS ON SCHEMA silver;

-- 2. Máscara de columna: el identificador (seudonimizado) del autor solo se ve si se pertenece a pii_lectores.
CREATE OR REPLACE FUNCTION gold.mascara_usuario(usuario_hash STRING)
  RETURNS STRING
  COMMENT 'Oculta el identificador del autor salvo para el grupo pii_lectores'
  RETURN CASE WHEN is_member('pii_lectores') THEN usuario_hash
              ELSE concat('****', right(usuario_hash, 4)) END;

ALTER TABLE gold.fact_resenas ALTER COLUMN usuario_hash SET MASK gold.mascara_usuario;

-- 3. Filtro de fila: quien no está en analistas_global solo ve los géneros Indie y Action.
CREATE OR REPLACE FUNCTION gold.filtro_genero(genero STRING)
  RETURNS BOOLEAN
  COMMENT 'analistas_global ve todo, el resto solo Indie y Action'
  RETURN is_member('analistas_global') OR genero IN ('Indie', 'Action');

ALTER TABLE gold.mart_top_juegos SET ROW FILTER gold.filtro_genero ON (genero_principal);

-- Comprobación (sin pertenecer a ningún grupo): identificador enmascarado y solo dos géneros
SELECT resena_id, usuario_hash FROM gold.fact_resenas ORDER BY resena_id LIMIT 5;
SELECT genero_principal, count(*) AS filas FROM gold.mart_top_juegos GROUP BY genero_principal;
-- Después se crean los grupos con el usuario dentro (Settings > Identity and access > Groups, o el CLI)
-- y se repiten las dos consultas (is_member tarda unos minutos en enterarse):
--   databricks groups create --json '{"displayName":"pii_lectores","members":[{"value":"<id usuario>"}]}'
--   databricks groups create --json '{"displayName":"analistas_global","members":[{"value":"<id usuario>"}]}'

-- 4. Metadatos: comentarios y etiquetas
COMMENT ON TABLE gold.fact_resenas IS 'Hechos de reseñas de Steam: una fila por reseña. Fuente: silver.resenas + silver.juegos';
ALTER TABLE gold.fact_resenas ALTER COLUMN recomendado COMMENT 'true si el autor recomienda el juego';
ALTER TABLE gold.fact_resenas ALTER COLUMN precio_en_carga COMMENT 'Precio del juego (USD) vigente cuando se cargó la reseña';
ALTER TABLE gold.fact_resenas ALTER COLUMN usuario_hash COMMENT 'SHA-256 del steamid del autor (seudónimo, enmascarado)';

ALTER TABLE gold.fact_resenas SET TAGS ('capa' = 'gold', 'dominio' = 'resenas', 'contiene_pii' = 'si');
ALTER TABLE gold.fact_resenas ALTER COLUMN usuario_hash SET TAGS ('pii' = 'seudonimo');
ALTER TABLE gold.dim_juego SET TAGS ('capa' = 'gold', 'dominio' = 'catalogo');
ALTER TABLE silver.resenas SET TAGS ('capa' = 'silver', 'dominio' = 'resenas', 'contiene_pii' = 'si');
ALTER TABLE silver.resenas ALTER COLUMN usuario_hash SET TAGS ('pii' = 'seudonimo');

-- Inventario de columnas con datos personales
SELECT catalog_name, schema_name, table_name, column_name, tag_value
FROM system.information_schema.column_tags
WHERE catalog_name = 'proyecto_dp750_steam' AND tag_name = 'pii';

-- 5. Linaje: Catalog Explorer > gold.fact_resenas > Linaje (capturas/)
