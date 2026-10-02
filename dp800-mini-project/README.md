# dp800-mini-project

Proyecto de certificacion DP-800 - Nivel 2.

## Objetivo

Construir una base de datos de soporte tecnico con capacidades de analitica,
seguridad y busqueda semantica/vectorial en SQL Server 2025.

## Estructura

- `database/`: creacion, datos, objetos programables, seguridad e indices.
- `ai/`: modelo externo, embeddings y busqueda vectorial.
- `tests/`: pruebas funcionales y de calidad de datos.
- `docs/`: arquitectura y documentacion del proyecto.
- `presentation/`: presentacion de defensa del proyecto.

## Orden de ejecucion

1. `database/01_create_database.sql`
2. `database/02_create_tables.sql`
3. `database/03_insert_data.sql`
4. `database/04_views.sql`
5. `database/05_procedures.sql`
6. `database/06_security.sql`
7. `database/07_indexes.sql`
8. Scripts de `ai/`
9. `tests/tests.sql`

> Las capacidades de IA y vectores pueden requerir SQL Server 2025 Preview,
> una configuracion de extensibilidad habilitada y el modelo local disponible.
