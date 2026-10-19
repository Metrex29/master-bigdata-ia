# Ejercicio 5: Comunicación al equipo de ERP

**Asunto:** Incidencia de integración DWH: Categoría `CO_PE` ausente en maestro ERP

Hola equipo de ERP,

Durante las pruebas de calidad de la capa Gold del nuevo Data Warehouse, hemos detectado que en el catálogo de productos del CRM existen 7 artículos (pedales) asignados a la categoría `CO_PE`. Sin embargo, este código no existe en vuestra tabla maestra de categorías (`PX_CAT_G1V2`). 

Como resultado, en nuestros informes analíticos las ventas de estos pedales aparecen desagrupadas con categoría nula.

Por favor, confirmad si podéis dar de alta la fila correspondiente al código `CO_PE` en la tabla maestra del ERP para que en la próxima carga diaria quede vinculado correctamente.

Gracias,