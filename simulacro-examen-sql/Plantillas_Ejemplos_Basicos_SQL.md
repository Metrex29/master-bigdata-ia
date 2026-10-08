# 📝 Plantillas y Ejemplos Genéricos SQL (Paso a Paso)

Este documento no usa las tablas complicadas del examen. Utiliza ejemplos muy simples (como empleados, clientes o notas) repletos de comentarios para que entiendas la lógica pura de cada paso y puedas aplicarla a cualquier examen.

---

## 1. Múltiples JOINs (Cruzando tablas)
**El concepto:** Juntar información de diferentes tablas buscando la "llave" que las conecta.

```sql
SELECT 
    -- 3. Finalmente, elegimos qué columnas queremos ver
    a.nombre_alumno, 
    c.nombre_curso, 
    a.nota
-- 1. Empezamos por la tabla principal
FROM alumnos a
-- 2. La unimos con los cursos usando la columna ID que tienen en común
INNER JOIN cursos c ON a.curso_id = c.curso_id
-- 4. Ponemos el filtro si nos lo piden
WHERE a.nota >= 5;
```

---

## 2. Subconsulta Escalar (Comparar contra una media o total)
**El concepto:** El enunciado te pide comparar a alguien contra el "total global" o la "media de todos".

```sql
SELECT nombre, salario
FROM empleados
WHERE salario > (
    -- PASO CLAVE: Esta subconsulta se ejecuta primero de forma invisible.
    -- Calcula la media de todos (ej: 1500€).
    -- Luego el WHERE evalúa: WHERE salario > 1500
    SELECT AVG(salario) FROM empleados
);
```

---

## 3. Subconsultas Anidadas (El truco del `IN` para evitar JOINs)
**El concepto:** Si te prohíben usar JOIN, filtras en "efecto muñeca rusa" usando el comando `IN`.

```sql
SELECT marca, modelo
FROM coches
WHERE propietario_id IN (
    -- 2. Busca los IDs de las personas que viven en Madrid
    SELECT persona_id 
    FROM personas 
    WHERE ciudad = 'Madrid'
    -- 1. SQL ejecuta primero la capa más profunda y va subiendo.
);
```

---

## 4. CTE Simple (Un paso previo necesario)
**El concepto:** Necesitamos hacer una agrupación matemática antes de poder cruzar con otras tablas.

```sql
WITH gastos_totales AS (
    -- PASO 1: Creamos la tabla temporal en memoria.
    -- Agrupamos cuánto ha gastado en total cada cliente.
    SELECT cliente_id, SUM(importe) AS total_gastado
    FROM compras
    GROUP BY cliente_id
)
-- PASO 2: Consulta final.
SELECT c.nombre, g.total_gastado
FROM clientes c
-- Hacemos JOIN con nuestra CTE como si fuera una tabla normal
INNER JOIN gastos_totales g ON c.cliente_id = g.cliente_id
-- Ahora ya podemos filtrar tranquilamente usando ese total
WHERE g.total_gastado > 100;
```

---

## 5. CTEs Encadenadas (El Pipeline o Tubería)
**El concepto:** El ejercicio es muy largo, así que lo partimos en 3 pasos lógicos. Cada paso lee del anterior.

```sql
-- Usamos una coma (,) al final de cada paso para encadenarlos
WITH paso1_filtrar AS (
    -- Filtramos solo las ventas de este año
    SELECT venta_id, cliente_id, importe 
    FROM ventas 
    WHERE anio = 2026
),
paso2_unir AS (
    -- Leemos de 'paso1_filtrar'. Le unimos el país del cliente.
    SELECT v.venta_id, c.pais, v.importe
    FROM paso1_filtrar v
    INNER JOIN clientes c ON v.cliente_id = c.cliente_id
),
paso3_agrupar AS (
    -- Leemos de 'paso2_unir'. Hacemos las matemáticas por país.
    SELECT pais, SUM(importe) AS total_pais
    FROM paso2_unir
    GROUP BY pais
)
-- CONSULTA FINAL: Leemos del último paso y mostramos el resultado.
SELECT pais, total_pais 
FROM paso3_agrupar 
ORDER BY total_pais DESC;
```

---

## 6. CTE Recursiva (Jerarquías puras)
**El concepto:** Recorrer árboles organizativos (jefes y empleados). El Ancla + El Bucle.

```sql
WITH Jerarquia_Empleados AS (
    -- PASO 1: EL ANCLA (Caso Base)
    -- Buscamos al CEO de la empresa (el único que NO tiene jefe)
    SELECT empleado_id, nombre, 0 AS nivel, CAST(nombre AS NVARCHAR(MAX)) AS ruta
    FROM empleados
    WHERE jefe_id IS NULL

    UNION ALL

    -- PASO 2: EL MOTOR RECURSIVO (Bucle)
    -- Buscamos a los "hijos" (empleados) del nivel anterior
    SELECT 
        e.empleado_id, 
        e.nombre, 
        j.nivel + 1, -- Le suma 1 al nivel de su jefe
        CAST(j.ruta + ' > ' + e.nombre AS NVARCHAR(MAX)) -- Le pega su nombre a la ruta del jefe
    FROM empleados e
    -- CLAVE: El jefe de este empleado (e.jefe_id) es el empleado del nivel anterior (j.empleado_id)
    INNER JOIN Jerarquia_Empleados j ON e.jefe_id = j.empleado_id
)
-- PASO 3: Ejecutamos todo el árbol
SELECT * FROM Jerarquia_Empleados;
```

---

## 7. Vistas y el UNION ALL
**El concepto:** Apilar dos consultas distintas (ej: ventas online y ventas físicas) en una sola tabla guardada.

```sql
-- PASO 1: Ponemos el "sombrero" para guardar la consulta como vista
CREATE OR ALTER VIEW vw_todas_las_ventas AS

    -- PASO 2: Primera consulta (debe tener X columnas)
    SELECT fecha, 'Online' AS tipo, importe 
    FROM ventas_internet

    UNION ALL -- El pegamento mágico

    -- PASO 3: Segunda consulta (debe tener las MISMAS X columnas)
    SELECT fecha, 'Física' AS tipo, importe 
    FROM ventas_tienda;
```

---

## 8. Crear tablas estáticas (SELECT INTO y #Temporales)
**El concepto:** Guardar el resultado de un SELECT en una tabla nueva en lugar de solo verlo por pantalla.

```sql
-- SIEMPRE borrar antes por si ejecutas el código dos veces
DROP TABLE IF EXISTS dbo.clientes_vip;

-- El INTO se pone justo antes del FROM
SELECT cliente_id, nombre, total_comprado
INTO dbo.clientes_vip -- Para tabla temporal (se borra sola luego), pon: INTO #clientes_vip
FROM clientes
WHERE total_comprado > 50000;
```
