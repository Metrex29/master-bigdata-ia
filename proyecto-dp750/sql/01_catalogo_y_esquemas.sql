-- Proyecto DP-750: catálogo, esquemas y volúmenes.
-- En Databricks Free Edition el metastore usa el almacenamiento por defecto, así que no hace falta MANAGED LOCATION.
-- (En un workspace de Azure cuyo metastore no tenga ubicación raíz hay que añadir MANAGED LOCATION 'abfss://...').

CREATE CATALOG IF NOT EXISTS proyecto_dp750_steam
  COMMENT 'Proyecto final DP-750: catálogo y reseñas de juegos de Steam';

USE CATALOG proyecto_dp750_steam;

CREATE SCHEMA IF NOT EXISTS bronze COMMENT 'Datos tal cual llegan de los ficheros, con columnas de auditoría';
CREATE SCHEMA IF NOT EXISTS silver COMMENT 'Datos validados, deduplicados y con historial (SCD1/SCD2)';
CREATE SCHEMA IF NOT EXISTS gold   COMMENT 'Modelo dimensional y data marts para informes';

-- Volumen con los datasets públicos descargados de Hugging Face (se suben con el CLI, ver README)
CREATE VOLUME IF NOT EXISTS bronze.origen  COMMENT 'Datasets originales: juegos/games.parquet y resenas/part.*.parquet';
-- Volumen donde el "sistema de origen" deja los ficheros de cada carga
CREATE VOLUME IF NOT EXISTS bronze.landing COMMENT 'Ficheros de entrada por fuente y carga: <fuente>/<carga>/';

SHOW SCHEMAS IN proyecto_dp750_steam;
