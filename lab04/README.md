# Laboratorio 04: Azure SQL Database y GitHub Copilot

Práctica de creación, conexión y análisis de una base de datos Azure SQL usando
Visual Studio Code y GitHub Copilot.

## Objetivos

- Crear un servidor y una base de datos en Azure SQL.
- Conectar la base de datos desde Visual Studio Code.
- Generar objetos T-SQL para AdventureWorksLT.
- Revisar una consulta y aplicar buenas prácticas de legibilidad, seguridad y
  rendimiento.

## Contenido

- [`lab04.md`](lab04.md): guía completa de la práctica, con instrucciones y
  capturas.
- [`usp_GetCustomerOrderSummary.sql`](usp_GetCustomerOrderSummary.sql):
  procedimiento almacenado que resume los pedidos de los clientes.
- [`vw_ProductSalesAnalysis.sql`](vw_ProductSalesAnalysis.sql): vista con
  métricas de ventas por producto y categoría.
- [`query_optimization.sql`](query_optimization.sql): consulta utilizada para
  revisar oportunidades de optimización.
- [`img/`](img/): capturas de pantalla organizadas por paso.
- [`lab04.pdf`](lab04.pdf): versión PDF de la guía.

## Requisitos

- Suscripción de Azure con permisos para crear recursos SQL.
- Visual Studio Code.
- Extensión de SQL Server para Visual Studio Code.
- Base de datos AdventureWorksLT o un esquema compatible.
- GitHub Copilot, si se desea repetir la generación y revisión asistida.

## Flujo de trabajo

1. Provisiona el servidor y la base de datos en Azure SQL.
2. Configura las reglas de red necesarias para tu equipo.
3. Conecta la base de datos desde Visual Studio Code.
4. Ejecuta y revisa los scripts T-SQL del directorio.
5. Comprueba los resultados y el plan de ejecución de la consulta optimizada.
6. Elimina la base de datos y los recursos de Azure cuando termines para evitar
   costes innecesarios.

## Seguridad

No guardes contraseñas, claves ni cadenas de conexión en este repositorio.
Configura únicamente las direcciones IP necesarias y elimina los recursos de
prueba después de completar el laboratorio.

Para conocer todos los pasos y las capturas asociadas, consulta
[`lab04.md`](lab04.md).
