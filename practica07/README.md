# Práctica 07 - Caso de estudio SonoraDB

**Autor:** Metrex29

## ¿De qué va el proyecto?

Esta práctica consiste en trabajar con **SQL Server 2025** a través de un caso de estudio de una plataforma musical llamada **SonoraDB**.

El proyecto documenta, paso a paso, la creación y exploración de una base de datos para gestionar usuarios, artistas, canciones, géneros y reproducciones. También se crean playlists y se practican operaciones habituales de SQL para consultar, modificar y validar los datos.

La práctica incluye:

- Comprobación de la versión del motor y del nivel de compatibilidad.
- Creación de tablas con claves primarias y foráneas.
- Carga y verificación de datos.
- Consultas con `SELECT`, `WHERE`, `ORDER BY`, `DISTINCT`, `TOP`, `OFFSET` y `FETCH`.
- Uso de expresiones y funciones como `CASE`, `CONCAT`, `DATEDIFF`, `CAST` y `ISNULL`.
- Funciones de agregación con `GROUP BY` y `HAVING`.
- Relaciones entre tablas mediante `INNER JOIN`, `LEFT JOIN` y `SELF JOIN`.
- Combinación de resultados mediante `UNION` y `UNION ALL`.
- Creación y modificación de tablas con `CREATE TABLE` y `ALTER TABLE`.
- Inserción, actualización y borrado de datos con `INSERT`, `UPDATE` y `DELETE`.
- Uso de restricciones, transacciones, `ROLLBACK` y borrado seguro con `DROP TABLE IF EXISTS`.

## Mapa del proyecto

```text
practica07/
├── README.md              # Descripción, autor y mapa del proyecto
├── practica07.md         # Memoria completa con los pasos, consultas y respuestas
└── img/                   # Capturas de pantalla y evidencias de los ejercicios
    ├── img1.png ... img6.png       # Evidencias de la preparación de SonoraDB
    ├── ejer1.png ... ejer24.png    # Evidencias de exploración y consultas
    ├── ejer25-1.png
    ├── ejer25-2.png
    ├── ejer26.png ... ejer27.png
    ├── ejer28-1.png
    ├── ejer28-2.png
    └── ejer29.png ... ejer39.png   # Evidencias de DDL y DML
```

## Organización de la práctica

| Apartado | Contenido |
|---|---|
| Preparación | Comprobación del motor, creación de `SonoraDB`, tablas y carga de datos |
| 1. Exploración | Versión, tablas, columnas y metadatos |
| 2. Consultas básicas | `SELECT`, filtros, ordenación, valores nulos y paginación |
| 3. Expresiones y funciones | Clasificación, fechas, textos y conversiones de tipos |
| 4. Agregaciones | `COUNT`, `SUM`, `AVG`, `GROUP BY` y `HAVING` |
| 5. `JOIN` y `UNION` | Relaciones entre tablas, usuarios sin actividad y países |
| 6. DDL | Creación y modificación de playlists y sus restricciones |
| 7. DML | Inserción, actualización, validación, borrado y transacciones |

## Cómo consultar el proyecto

1. Abre `practica07.md` para seguir la práctica completa.
2. Ejecuta las consultas SQL en SQL Server 2025 o en un entorno compatible.
3. Consulta las imágenes de `img/` para ver las evidencias de cada ejercicio.

> Las consultas están documentadas como material académico y deben ejecutarse sobre una base de datos de pruebas para no modificar datos importantes.

## Tecnologías

- SQL Server 2025.
- T-SQL.
- Markdown.
