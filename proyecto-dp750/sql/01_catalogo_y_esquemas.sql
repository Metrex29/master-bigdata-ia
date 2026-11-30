-- Proyecto DP-750: catálogo, esquemas y volumen de aterrizaje.
-- El metastore no tiene storage root, así que el catálogo necesita MANAGED LOCATION
-- (se usa la ubicación externa del workspace).

CREATE CATALOG IF NOT EXISTS proyecto_dp750_carlos
  MANAGED LOCATION 'abfss://unity-catalog-storage@dbstoragegn3wa4z2htfyc.dfs.core.windows.net/7405605860874337/proyecto_dp750'
  COMMENT 'Proyecto final DP-750: pedidos, clientes y envíos de una tienda ficticia';

USE CATALOG proyecto_dp750_carlos;

CREATE SCHEMA IF NOT EXISTS bronze COMMENT 'Datos tal cual llegan de los ficheros, con columnas de auditoría';
CREATE SCHEMA IF NOT EXISTS silver COMMENT 'Datos validados, deduplicados y con historial (SCD1/SCD2)';
CREATE SCHEMA IF NOT EXISTS gold   COMMENT 'Modelo dimensional y data marts para informes';

-- Volumen gestionado donde el sistema de origen deja los ficheros (CSV, Parquet, JSON)
CREATE VOLUME IF NOT EXISTS bronze.landing COMMENT 'Ficheros de entrada por fuente y carga: <fuente>/<carga>/';

SHOW SCHEMAS IN proyecto_dp750_carlos;
