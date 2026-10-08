 # Laboratorio 04: diseñar e implementar soluciones SQL con herramientas asistidas por IA
 ## Requisitos previos

 - Una suscripción de Azure activa.
 - Una cuenta de GitHub con acceso a GitHub Copilot.
 - Visual Studio Code instalado.
 - Conocimientos básicos de Azure SQL Database y T-SQL.

 ## 1. Crear una base de datos Azure SQL

 ### 1.1 Abrir Azure SQL

 1. Entra en [Azure Portal](https://portal.azure.com/).
 2. En la barra de búsqueda, escribe **SQL databases** o **Bases de datos SQL**.
 3. Abre **SQL databases** y selecciona **+ Crear** > **Base de datos SQL**.

 ### 1.2 Configurar la pestaña Básico

 Completa los campos siguientes:

![alt text](img\image.png)

 ### 1.3 Configurar la red

 1. Selecciona **Siguiente: Redes**.
 2. En **Método de conectividad**, selecciona **Punto de conexión público**.
 3. En **Permitir que los servicios y recursos de Azure accedan a este servidor**, selecciona **Sí**.
 4. En **Agregar la dirección IP del cliente actual**, selecciona **Sí**.
 5. Deja el resto de opciones con sus valores predeterminados, salvo que tu entorno requiera otra configuración.

![alt text](img\img2.png)

 ### 1.4 Usar los datos de ejemplo

 1. Selecciona **Siguiente: Seguridad**.
 2. Selecciona **Siguiente: Configuración adicional**.
 3. En **Usar datos existentes**, selecciona **Ejemplo**.
 4. Comprueba que se va a crear la base de datos de ejemplo **AdventureWorksLT**.
 5. Selecciona **Revisar y crear**.
 6. Revisa la configuración y selecciona **Crear**.
 7. Espera a que finalice la implementación.
 8. Selecciona **Ir al recurso** para abrir la base de datos.

 **Captura 4. Implementación completada**
![alt text](img\img3.png)

 ## 2. Configurar Visual Studio Code y GitHub Copilot

 1. Abre Visual Studio Code.
 2. Selecciona el icono **Extensiones** de la barra de actividades o pulsa `Ctrl+Shift+X`.
 3. Busca e instala estas extensiones:
	 - **GitHub Copilot Chat**, de GitHub.
	 - **SQL Server (mssql)**, de Microsoft.
 4. Selecciona el icono **Cuentas** de la barra de actividades.
 5. Selecciona **Iniciar sesión para usar GitHub Copilot** e inicia sesión con tu cuenta de GitHub.
 6. Comprueba que aparece el icono de Copilot en la barra de estado.

 **Captura 5. Extensiones instaladas y Copilot activo**

![alt text](img\img4.png)

 ## 3. Conectar Visual Studio Code con Azure SQL

 1. En Visual Studio Code, selecciona el icono **SQL Server** de la barra de actividades.
 2. Selecciona **Agregar conexión**.
 3. Introduce estos datos:

 | Campo | Valor |
 |---|---|
 | Nombre del servidor | El nombre completo del servidor, por ejemplo `tu-servidor.database.windows.net` |
 | Nombre de la base de datos | `AdventureWorksLT` |
 | Tipo de autenticación | `SQL Login` o **Inicio de sesión de SQL** |
 | Nombre de usuario | El administrador SQL creado en Azure |
 | Contraseña | La contraseña del administrador SQL |
 | Confiar en el certificado del servidor | `True` o **Verdadero** |

 4. Selecciona **Conectar**.
 5. Si aparece una confirmación sobre el certificado, acéptala solo si estás usando el servidor que acabas de crear.
 6. Comprueba que la conexión aparece en el panel **Conexiones**.
 7. Expande la conexión y verifica que aparecen **Tablas**, **Vistas** y **Procedimientos almacenados**.

 **Captura 6. Conexión a AdventureWorksLT**

 <!-- Inserta aquí la captura del panel Conexiones con AdventureWorksLT expandida. -->

 ## 4. Crear instrucciones personalizadas para Copilot

 Estas instrucciones hacen que Copilot siga unas convenciones comunes al generar T-SQL.

 1. Abre en Visual Studio Code la carpeta que usarás para el proyecto de base de datos.
 2. En la raíz de esa carpeta, crea un directorio llamado `.github`.
 3. Dentro de `.github`, crea el archivo `copilot-instructions.md`.
 4. Pega el contenido siguiente:

 ```markdown
 # T-SQL Development Guidelines for Copilot

 ## Naming Conventions
 - Tables: PascalCase, singular form (Customer, Product, SalesOrder)
 - Columns: PascalCase (FirstName, OrderDate, UnitPrice)
 - Stored procedures: usp_ActionEntity (usp_GetCustomerOrders, usp_InsertProduct)
 - Views: vw_EntityDescription (vw_ActiveCustomers, vw_ProductInventory)
 - Indexes: IX_TableName_ColumnName

 ## T-SQL Style Guidelines
 - Always use explicit column lists in SELECT statements (avoid SELECT *)
 - Include schema prefix for all objects (SalesLT.Product, SalesLT.Customer)
 - Use ANSI JOIN syntax (INNER JOIN, LEFT JOIN) instead of comma-separated tables
 - Include SET NOCOUNT ON at the beginning of stored procedures
 - Use TRY...CATCH blocks for error handling in stored procedures

 ## Security Requirements
 - Use parameterized queries, never concatenate user input
 - Never include actual credentials or connection strings in code
 - Use least-privilege principles for GRANT statements

 ## Comments
 - Include a header comment with procedure name, purpose, and author
 - Add inline comments for complex logic
 ```

 5. Guarda el archivo.

 **Captura 7. Archivo de instrucciones personalizado**

 <!-- Inserta aquí la captura de `.github/copilot-instructions.md`. -->

 ## 5. Generar un procedimiento almacenado con Copilot

 1. Crea el archivo `usp_GetCustomerOrderSummary.sql`.
 2. Abre el panel **Copilot Chat** con `Ctrl+Alt+I` o mediante el icono de Copilot.
 3. En la parte inferior izquierda del panel, selecciona el modo **Ask** o **Preguntar**.
 4. Escribe este prompt:

 ```text
 Create a stored procedure named usp_GetCustomerOrderSummary that retrieves customer order information from the AdventureWorksLT database. The procedure should:
 - Accept a @CustomerID parameter (optional, if NULL return all customers)
 - Return customer name, total number of orders, total order amount, and last order date
 - Join SalesLT.Customer, SalesLT.SalesOrderHeader, and SalesLT.SalesOrderDetail tables
 - Include error handling with TRY...CATCH
 - Follow the T-SQL guidelines in the instruction file
 ```

 5. Revisa el código generado. Comprueba especialmente los nombres, los `JOIN`, la suma del importe y el tratamiento de `NULL`.
 6. Si falta la cabecera o `SET NOCOUNT ON`, pide a Copilot:

 ```text
 Add a comment header and ensure the procedure uses SET NOCOUNT ON
 ```

 7. Copia el procedimiento final en `usp_GetCustomerOrderSummary.sql`.
 8. Ejecuta el procedimiento desde una consulta SQL y comprueba que devuelve resultados. Si Copilot no incluye una consulta de prueba, usa una llamada equivalente a:

 ```sql
 EXEC SalesLT.usp_GetCustomerOrderSummary @CustomerID = NULL;
 ```

 **Captura 8. Procedimiento generado y revisado**

 <!-- Inserta aquí la captura del prompt y del código generado, sin mostrar credenciales. -->

 ## 6. Generar una vista con Copilot

 1. Crea el archivo `vw_ProductSalesAnalysis.sql`.
 2. En Copilot Chat, escribe:

 ```text
 Create a view named vw_ProductSalesAnalysis that shows:
 - Product name and category
 - Total quantity sold
 - Total revenue
 - Average sale price
 - Number of orders containing this product

 Use the SalesLT schema tables and follow the T-SQL guidelines.
 ```

 3. Revisa que la vista use el esquema `SalesLT`, listas explícitas de columnas y la sintaxis ANSI para los `JOIN`.
 4. Copia el código final en `vw_ProductSalesAnalysis.sql`.
 5. Ejecuta la vista para comprobarla:

 ```sql
 SELECT TOP (20)
	  ProductName,
	  ProductCategory,
	  TotalQuantitySold,
	  TotalRevenue,
	  AverageSalePrice,
	  OrderCount
 FROM SalesLT.vw_ProductSalesAnalysis;
 ```

 > Los nombres de las columnas de la consulta de prueba deben coincidir con los alias que haya generado Copilot.

 **Captura 9. Vista generada**

 <!-- Inserta aquí la captura de la vista y de su resultado. -->

 ## 7. Pedir a Copilot que explique código existente

 1. En el panel de conexiones SQL, expande **Vistas** de la base de datos.
 2. Busca `SalesLT.vGetAllCategories`.
 3. Haz clic derecho y selecciona **Script as Create** o **Crear script**.
 4. Selecciona todo el código de la vista en el editor.
 5. Abre Copilot Chat y escribe:

 ```text
 Explain what this view does and how the recursive CTE works
 ```

 6. Lee la explicación y comprueba que identifica el propósito de la vista, las columnas devueltas, la condición de unión y el funcionamiento de la CTE recursiva.

 **Captura 10. Explicación de la vista**

 <!-- Inserta aquí la captura del código seleccionado y de la respuesta de Copilot. -->

 ## 8. Solicitar sugerencias de optimización de consultas

 1. Crea el archivo `query_optimization.sql`.
 2. Pega esta consulta inicial:

 ```sql
 SELECT *
 FROM SalesLT.SalesOrderHeader h, SalesLT.SalesOrderDetail d, SalesLT.Product p
 WHERE h.SalesOrderID = d.SalesOrderID
 AND d.ProductID = p.ProductID
 AND h.OrderDate > '2008-01-01'
 ```

 3. Selecciona la consulta.
 4. Abre Copilot Chat.
 5. Escribe:

 ```text
 Review this query and suggest optimizations following best practices. Explain each improvement.
 ```

 6. Revisa que las sugerencias incluyan:
	 - Sustituir las uniones implícitas por `INNER JOIN` explícitos.
	 - Sustituir `SELECT *` por las columnas necesarias.
	 - Mantener los prefijos de esquema.
	 - Considerar índices adecuados, sin crearlos automáticamente sin analizar el plan de ejecución.
 7. Guarda la consulta y las recomendaciones de Copilot en `query_optimization.sql`.

 **Captura 11. Recomendaciones de optimización**

 <!-- Inserta aquí la captura de la consulta seleccionada y de las sugerencias de Copilot. -->

 ## 9. Limpieza de recursos

 Si no vas a reutilizar la base de datos ni los archivos del laboratorio:

 1. En Azure Portal, abre el grupo de recursos utilizado en este laboratorio.
 2. Selecciona **Eliminar grupo de recursos**.
 3. Escribe el nombre del grupo de recursos para confirmar.
 4. Selecciona **Eliminar**.
 5. En Visual Studio Code, abre **Cuentas** y selecciona **Cerrar sesión** de GitHub Copilot si ya no necesitas mantener la sesión abierta.

 > La eliminación del grupo de recursos borra todos los recursos que contiene. Comprueba antes que no haya otros recursos importantes.

 **Captura 12. Recursos eliminados**

 <!-- Inserta aquí la captura de la confirmación de eliminación, si el profesor la solicita. -->

 ## Comprobación final

 - [ ] Se creó `AdventureWorksLT` con los datos de ejemplo.
 - [ ] Se instalaron GitHub Copilot Chat y SQL Server (mssql).
 - [ ] Visual Studio Code se conectó correctamente a Azure SQL.
 - [ ] Se creó `.github/copilot-instructions.md`.
 - [ ] Se generó y revisó `usp_GetCustomerOrderSummary.sql`.
 - [ ] Se generó y revisó `vw_ProductSalesAnalysis.sql`.
 - [ ] Se explicó `SalesLT.vGetAllCategories` con Copilot.
 - [ ] Se analizaron las optimizaciones de `query_optimization.sql`.
 - [ ] Se eliminaron los recursos de Azure si ya no eran necesarios.

 **Fuente:** [laboratorio oficial de Microsoft Learning](https://microsoftlearning.github.io/mslearn-sql-developer/Instructions/Labs/04-design-implement-sql-solutions-ai-assisted-tools.html)
