# Laboratorio 04: Azure SQL Database y GitHub Copilot

En esta práctica se crea una base de datos Azure SQL, se conecta desde Visual
Studio Code y se utiliza GitHub Copilot para generar objetos T-SQL y revisar una
consulta existente.

## Objetivos

- Provisionar un servidor y una base de datos en Azure SQL.
- Conectar la base de datos desde Visual Studio Code.
- Crear un procedimiento almacenado y una vista sobre AdventureWorksLT.
- Aplicar recomendaciones de legibilidad, seguridad y rendimiento a una consulta.

## 1. Provisionar Azure SQL Database

En el portal de Azure, crea un recurso de SQL Database. Configura primero el
servidor lógico y, a continuación, la base de datos que utilizarás en la
práctica.

![Formulario de creación del servidor lógico de Azure SQL](img/01-crear-servidor.png)

### Configurar las redes

En la sección **Networking**, selecciona la configuración de acceso que
corresponda al laboratorio. Si la conexión se hará desde el equipo local,
añade la dirección IP autorizada y evita abrir el acceso a todas las redes
salvo que sea estrictamente necesario.

![Configuración de redes del servidor](img/02-configurar-redes.png)

### Revisar la configuración adicional

Comprueba las opciones de almacenamiento, seguridad, redundancia y método de
autenticación. Mantén los valores mínimos necesarios para la práctica.

![Configuración adicional de Azure SQL](img/03-configuracion-adicional.png)

Antes de crear el recurso, revisa el resumen completo y corrige cualquier
configuración incorrecta.

![Resumen de validación y creación](img/04-revisar-y-crear.png)

Pulsa **Create** y espera a que finalice el despliegue.

## 2. Conectar Azure SQL desde Visual Studio Code

Instala y habilita una extensión compatible con SQL Server en Visual Studio
Code. La extensión permite registrar la conexión, abrir consultas y ejecutarlas
contra la base de datos.

![Extensión de SQL Server para Visual Studio Code](img/05-instalar-extension.png)

Configura una conexión nueva con el servidor y la base de datos creados en el
paso anterior. Introduce las credenciales directamente en el formulario de la
extensión y no las escribas en los archivos del proyecto.

![Configuración de la conexión a Azure SQL](img/06-conectar-base-datos.png)

Cuando la conexión aparezca activa, selecciona la base de datos correcta antes
de ejecutar cualquier script.

![Conexión activa a la base de datos](img/07-conexion-activa.png)

## 3. Preparar la estructura del laboratorio

Dentro del espacio de trabajo, crea una carpeta para los scripts de la
práctica. Una estructura recomendable es:

```text
lab04/
├── lab04.md
├── usp_GetCustomerOrderSummary.sql
├── vw_ProductSalesAnalysis.sql
└── query_optimization.sql
```

![Estructura de archivos del laboratorio](img/08-estructura-carpetas.png)

## 4. Generar un procedimiento almacenado con Copilot

Crea el archivo `usp_GetCustomerOrderSummary.sql`. El procedimiento debe
consultar las tablas `SalesLT.Customer`, `SalesLT.SalesOrderHeader` y
`SalesLT.SalesOrderDetail`.

![Creación del archivo del procedimiento almacenado](img/09-crear-procedimiento.png)

En el chat de Copilot, describe el resultado esperado y las restricciones
técnicas. Una petición precisa reduce las correcciones posteriores:

![Petición para generar el procedimiento almacenado](img/10-prompt-procedimiento.png)

Revisa el SQL generado antes de ejecutarlo. Comprueba especialmente el
parámetro opcional, los `JOIN`, las agregaciones, `SET NOCOUNT ON` y el bloque
`TRY...CATCH`.

## 5. Crear una vista de análisis de ventas

Crea el archivo `vw_ProductSalesAnalysis.sql` para resumir las ventas por
producto y categoría.

![Creación del archivo de la vista](img/11-crear-vista.png)

Pide a Copilot que incluya columnas explícitas, prefijos de esquema y
agregaciones para cantidad, ingresos, precio medio y número de pedidos.

![Petición para generar la vista de análisis](img/12-prompt-vista.png)

Selecciona la conexión de SQL Server y crea un script asociado a la base de
datos correcta.

![Creación del script SQL en Visual Studio Code](img/13-crear-script-sql.png)

Antes de ejecutarlo, valida que los nombres de tablas y columnas coincidan con
el esquema `SalesLT` disponible en AdventureWorksLT.

## 6. Revisar y optimizar una consulta

Abre `query_optimization.sql` y solicita a Copilot una revisión centrada en:

- Sustituir `SELECT *` por una lista explícita de columnas.
- Utilizar `INNER JOIN` o `LEFT JOIN` en lugar de joins implícitos.
- Parametrizar los valores variables, como la fecha inicial.
- Comprobar si los índices existentes ayudan al filtro y a los joins.

![Consulta preparada para su revisión](img/14-prompt-optimizacion.png)

Pide una explicación de cada cambio, no solo una reescritura automática. Así
podrás verificar que la optimización conserva el mismo resultado.

![Sugerencias de optimización de Copilot](img/15-revisar-optimizacion.png)

Acepta únicamente los cambios que hayas revisado. Compara la consulta original
y la propuesta, y valida el resultado con datos representativos.

![Aceptación de la optimización](img/16-aceptar-optimizacion.png)

Para una comparación objetiva, utiliza el plan de ejecución y, cuando sea
posible, mide lecturas lógicas y tiempo con `SET STATISTICS IO, TIME ON`.

Por ultimo no nos olvidemos de borrar la bbdd
