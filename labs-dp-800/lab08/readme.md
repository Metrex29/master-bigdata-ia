# Integración de soluciones SQL con servicios de Azure

**Autor:** Carlos Picon

## Propósito del proyecto

Este proyecto corresponde al laboratorio 08 de Microsoft Learn:

<https://microsoftlearning.github.io/mslearn-sql-developer/Instructions/Labs/08-integrate-sql-solutions-azure-services.html>

El objetivo es integrar una base de datos SQL con servicios de Azure mediante **Data API Builder (DAB)**. Durante el laboratorio se configura una API para exponer los datos de las tablas y vistas de SQL Server a través de endpoints REST y GraphQL, definiendo también entidades, relaciones, mapeos de campos y permisos de acceso.

La práctica utiliza una base de datos local con información de productos y categorías. La configuración permite consultar los datos y probar la API desde un entorno local.

## Rutas principales

```text
lab08/
├── readme.md
├── lab08.md
├── lab08.pdf
├── img/
└── product-catalog-api/
    └── dab-config.json
```

- `product-catalog-api/dab-config.json`: configuración de Data API Builder.
- `img/`: imágenes utilizadas en la documentación del laboratorio.
- `lab08.md`: desarrollo y evidencias de la práctica.
- `lab08.pdf`: versión PDF del laboratorio.
