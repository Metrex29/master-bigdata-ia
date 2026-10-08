1. La CTE no es magia, es una tabla más:

Mi error: Pensar que el SELECT principal iba a reconocer la columna cobrado de la CTE automáticamente.
Regla de oro: Para usar una columna de la CTE, es obligatorio hacer un JOIN con la CTE en la consulta principal usando un campo clave (ej: INNER JOIN importe_cobrado ic ON f.factura_id = ic.factura_id).

2. Ojo a qué tabla pertenece cada columna:

Mi error: Poner f.razon_social o c.importe.
Regla de oro: Antes de escribir el SELECT, piensa dónde vive cada dato. El nombre del cliente está en clientes (c.razon_social), el total original está en facturas (f.importe) y la suma está en la CTE (ic.cobrado). ¡Usa siempre los alias correctos!

3. El truco del INNER JOIN frente al LEFT JOIN:

Apunte: El enunciado pedía facturas que "han recibido algún cobro". Al hacer un INNER JOIN con la CTE de cobros, automáticamente desaparecen las facturas con 0 cobros. ¡Es un filtro gratis! (Si el examen pidiera todas las facturas, incluso las de 0 cobros, habría que usar LEFT JOIN y controlar los nulos con COALESCE(ic.cobrado, 0)).

4. Leer cada palabra del enunciado para no perder puntos tontos:

Mi error: Me dejé una columna en el SELECT y olvidé el desempate en el ORDER BY.
Regla de oro: Revisa la lista de columnas que pide el examen una a una. Si dice "en caso de empate por X", se añade al final con una coma: ORDER BY pendiente DESC, factura_id ASC.

5. ¡Punto y coma antes del WITH!

Mi error: Error de sintaxis en SSMS Incorrect syntax near 'f'.
Regla de oro: En SSMS, empieza SIEMPRE tus CTEs con un punto y coma: ;WITH nombre_cte AS (...). Esto salva la vida si el script anterior no se cerró bien.