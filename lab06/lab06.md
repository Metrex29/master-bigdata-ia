# Provision an Azure SQL Database

Primero creamos la base de datos.
![alt text](01-provision-azure-sql-database/image-1.png)
En la sección de red, establecemos la siguiente configuración:
![alt text](01-provision-azure-sql-database/image-2.png)
En la configuración adicional, establecemos estos valores:
![alt text](01-provision-azure-sql-database/image-3.png)
Revisamos la configuración y creamos la base de datos.
# Create the test workload
Conectamos nuestra base de datos a SSMS.
![alt text](02-create-test-workload/image-4.png)
Ejecutamos el siguiente script:
![alt text](02-create-test-workload/image-5.png)
Verificamos que se ejecuta correctamente.
![alt text](02-create-test-workload/image-6.png)
# Enable and configure Query Store
Ejecuta el siguiente script para habilitar Query Store y borrar cualquier dato anterior:
![alt text](03-enable-configure-query-store/image-7.png)
Verificamos el resultado.
![alt text](03-enable-configure-query-store/image-8.png)
# Analyze execution plans and add a missing index
En SSMS, selecciona «Incluir plan de ejecución real» (Ctrl+M) para habilitar la captura del plan.

Ejecuta la siguiente consulta que utiliza el equipo de atención al cliente para consultar los pedidos recientes de un cliente:
![alt text](04-analyze-execution-plans/image-9.png)
Se mostrará el siguiente error:
![alt text](04-analyze-execution-plans/image-10.png)
Copiamos la sugerencia y la pegamos en una nueva consulta:
![alt text](04-analyze-execution-plans/image-11.png)
Ejecutamos la nueva consulta, volvemos a la consulta principal y la ejecutamos de nuevo. El error ya no debería aparecer.
![alt text](04-analyze-execution-plans/image-12.png)
Crea el índice de cobertura. En lugar de seguir al pie de la letra la sugerencia del plan, añade una ordenación DESC en OrderDate para que el motor lea primero los pedidos más recientes sin necesidad de una ordenación adicional:
![alt text](04-analyze-execution-plans/image-13.png)
Ejecuta de nuevo la misma consulta. En el plan de ejecución, ahora deberías ver una búsqueda en índice (Index Seek) en IX_OrderHistory_CustomerDate en lugar de un escaneo de índice agrupado (Clustered Index Scan). En la pestaña «Mensajes», compara el nuevo valor de lecturas lógicas con el anterior.
![alt text](04-analyze-execution-plans/image-14.png)
# Use DMVs to find the most expensive queries
Ejecuta la siguiente consulta para encontrar las cinco consultas principales según el tiempo medio de CPU:

![alt text](05-use-dmvs/image-15.png)
El índice IX_OrderHistory_CustomerDate existente cubre las consultas que se filtran por CustomerID, pero el equipo del almacén de datos también ejecuta un informe que se filtra por Status y realiza una unión con la tabla Product. Ejecuta esta consulta varias veces para que el optimizador registre el índice que falta:
![alt text](05-use-dmvs/image-16.png)
Ahora consulta los DMV de índices que faltan para ver qué recomienda el optimizador para toda la carga de trabajo:
![alt text](05-use-dmvs/image-17.png)
# Simulate and detect a plan regression with Query Store
Configurar el escenario de regresión
Borrar el Query Store y volver a configurarlo para que se registre cada llamada a un procedimiento almacenado
![alt text](06-simulate-plan-regression/image-18.png)
![alt text](06-simulate-plan-regression/image-19.png)
![alt text](06-simulate-plan-regression/image-20.png)
Añade datos sesgados, de modo que un cliente tenga muchos más pedidos que los demás. Estos datos sesgados crean las condiciones para el «parameter sniffing», ya que dan al optimizador un motivo para elegir planes diferentes para cada cliente:
![alt text](06-simulate-plan-regression/image-21.png)
Actualizamos los datos.
![alt text](06-simulate-plan-regression/image-22.png)
Creamos el procedimiento.
![alt text](06-simulate-plan-regression/image-23.png)
## Cause the regression

// A partir de ahora, las capturas y los pasos se tomarán directamente de la página oficial de Microsoft.
1.![alt text](06-simulate-plan-regression/image-24.png)
2.
![alt text](06-simulate-plan-regression/image-25.png)
3.
![alt text](06-simulate-plan-regression/image-26.png)
4.
![alt text](06-simulate-plan-regression/image-27.png)
# Use the Query Store GUI to find and fix the regression
In SSMS Object Explorer, expand your database node.
Expand the Query Store folder.
Select Top Resource Consuming Queries.
![alt text](07-query-store-gui/image-28.png)
Hacemos clic derecho en el icono de la derecha para forzar un plan.
![alt text](07-query-store-gui/image-29.png)
Verificamos que el plan se ha ejecutado correctamente.
![alt text](07-query-store-gui/image-30.png)
2.
![alt text](07-query-store-gui/image-31.png)
3.
![alt text](07-query-store-gui/image-32.png)
Restore the covering index and clean up the stored procedure for the remaining exercises:

![alt text](07-query-store-gui/image-33.png)
# Apply a Query Store hint
In SSMS, select Include Actual Execution Plan (Ctrl+M) if it isn’t already enabled, and run the following query. This query groups orders by customer, product, category, and status, then applies multiple window functions with different partitions. Each partition requires a separate sort, which drives up the query cost:
![alt text](08-apply-query-store-hint/image-34.png)
Select the Execution Plan tab. Look for parallelism arrows (small yellow arrows) on operators like Hash Match, Sort, or Clustered Index Scan. These arrows indicate the optimizer chose a parallel plan. You should also see a Gather Streams operator that combines results from multiple threads.
![alt text](08-apply-query-store-hint/image-35.png)
Find the query_id for this query in Query Store:
![alt text](08-apply-query-store-hint/image-36.png)
Apply a MAXDOP 1 hint to force the query to run on a single thread:

![alt text](08-apply-query-store-hint/image-37.png)
Y, a continuación, eliminamos la sugerencia:
![alt text](08-apply-query-store-hint/image-38.png)
# Identify and resolve blocking
W1:
![alt text](09-identify-resolve-blocking/image-39.png)
W2:
![alt text](09-identify-resolve-blocking/image-40.png) (no hace nada porque está bloqueada por W1)
W3:
![alt text](09-identify-resolve-blocking/image-41.png)
Ejecutamos un rollback.
![alt text](09-identify-resolve-blocking/image-42.png)
# Cleanup
![alt text](10-cleanup/image-43.png)
Quitamos el forzado del plan.
![alt text](10-cleanup/image-44.png)
