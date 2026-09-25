# Práctica 05

La [práctica 05](practica05.md) presenta un análisis conceptual y una propuesta de plataforma de datos para el caso práctico de **Grupo Alimenta**.

Incluye:

- Clasificación de fuentes de datos como estructuradas, semiestructuradas o no estructuradas.
- Selección de formatos según el caso de uso: CSV, Parquet, Delta Lake, Avro y XML.
- Diferencias entre sistemas OLTP y OLAP.
- Identificación de responsabilidades en un equipo de datos.
- Comparativa de arquitecturas de datos por capas.
- Diseño de una arquitectura Bronze, Silver y Gold.
- Modelo dimensional en estrella para ventas.
- Métricas, controles de calidad y gobierno del dato.
- Aplicación de ciencia de datos y un asistente online.
- Elección entre modelos IaaS, PaaS y SaaS.
- Mapa de servicios de Azure y Microsoft Fabric por capa.

## Arquitectura propuesta

La solución propuesta utiliza **Microsoft Fabric** como plataforma analítica central:

```text
Fuentes operativas y externas
	|
	v
Ingesta: Data Factory / Event Hubs
	|
	v
Bronze: datos originales en OneLake
	|
	v
Silver: datos limpios y protegidos
	|
	v
Gold: modelo dimensional y métricas
	|
	v
Consumo: Power BI, modelos predictivos y asistente online
```

Los datos se conservan inicialmente en sus formatos de origen, como CSV, JSON y PDF. Las capas Silver y Gold utilizan Delta, basado en Parquet, para facilitar el control de cambios y el análisis histórico.

## Modelo analítico

El modelo Gold se organiza mediante un esquema en estrella:

- `fact_ventas`: una fila por línea de ticket, con unidades, importe, descuentos y margen.
- `dim_fecha`: calendario y atributos temporales.
- `dim_tienda`: información de las tiendas.
- `dim_producto`: catálogo y familias de producto.
- `dim_socio`: información de fidelización tratada según las políticas de privacidad.

## Tecnologías y servicios

- **Microsoft Fabric** y **OneLake** para la plataforma analítica.
- **Azure Data Factory** para cargas por lotes desde bases de datos, ficheros y APIs.
- **Azure Event Hubs** para las lecturas continuas de sensores.
- **Fabric Spark / PySpark** para limpieza y transformación.
- **Fabric Lakehouse / Warehouse** para el modelo analítico.
- **Power BI** para informes y cuadros de mando.
- **Microsoft Purview** para catálogo, linaje y gobierno del dato.
- **Azure SQL Database** y **Azure Cosmos DB** para las fuentes operativas.

## Estructura del repositorio

```text
.
├── README.md
├── practica05.md
├── practica05.pdf
└── image.png
```

## Uso

Esta carpeta contiene la documentación académica de la práctica en Markdown y PDF, además de la imagen utilizada en el documento. Para consultar la práctica, abre `practica05.md` o `practica05.pdf` desde cualquier visor compatible.

## Estado

La arquitectura descrita es una propuesta académica. No incluye actualmente código de ingesta, notebooks ejecutables, infraestructura desplegada ni cuadros de mando conectados a datos reales.
