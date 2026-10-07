# Parte 1. Subqueries
## Ejemplo 1. Subconsulta escalar en WHERE
Pregunta de negocio: ¿Qué canciones del catálogo duran más que la media?
Paso 1. Resolver la pregunta interna por separado:
```sql
SELECT AVG(duracion_seg) FROM dbo.canciones;
```
Devuelve **232**. 

Ojo: la media real es 232,2, pero `AVG` sobre una columna `int` devuelve un `int` y trunca los decimales.

**Paso 2.** Usar ese valor dentro de la consulta principal:

```sql
SELECT titulo, duracion_seg
FROM dbo.canciones
WHERE duracion_seg > (SELECT AVG(duracion_seg) FROM dbo.canciones)
ORDER BY duracion_seg DESC;
```
![alt text](img/image.png)
## Ejemplo 2. Subconsulta escalar en SELECT 
Pregunta de negocio: para las canciones de Luna Roja (artista 1), ¿Cuánto se desvía su duración de la media del catálogo?
```sql
SELECT titulo,
       duracion_seg,
       (SELECT AVG(duracion_seg) FROM dbo.canciones) AS media_catalogo,
       duracion_seg - (SELECT AVG(duracion_seg) FROM dbo.canciones) AS diferencia
FROM dbo.canciones
WHERE artista_id = 1;
``` 
![alt text](img/img2.png)
## Ejemplo 3. Subconsulta de lista con IN (y subconsultas anidadas)
Pregunta de negocio: ¿Qué canciones pertenecen a álbumes que tengan canciones de rock o pop?

```sql
SELECT nombre_usuario, plan_suscripcion
FROM dbo.usuarios
WHERE usuario_id IN (
    SELECT usuario_id
    FROM dbo.reproducciones
    WHERE cancion_id IN (
        SELECT cancion_id
        FROM dbo.canciones
        WHERE artista_id = (SELECT artista_id FROM dbo.artistas WHERE nombre = N'Nébula')
    )
)
ORDER BY nombre_usuario;
```
![alt text](img/img3.png)
## Ejemplo 4. Tabla derivada en FROM
Pregunta de negocio: ¿qué usuarios han reproducido 5 o más canciones?
**Paso 1.** La tabla derivada `t` calcula cuántas canciones ha reproducido cada usuario.
**Paso 2.** La consulta externa trata `t` como una tabla más: la une con `usuarios` y filtra.

```sql
SELECT u.nombre_usuario, u.plan_suscripcion, t.num_reproducciones
FROM (
    SELECT usuario_id, COUNT(*) AS num_reproducciones
    FROM dbo.reproducciones
    WHERE tipo_contenido = N'Canción'
    GROUP BY usuario_id
) AS t
JOIN dbo.usuarios AS u ON u.usuario_id = t.usuario_id
WHERE t.num_reproducciones >= 5
ORDER BY t.num_reproducciones DESC, u.nombre_usuario;
```
![alt text](img/img4.png)
## Ejemplo 5. Subconsulta correlacionada

**Pregunta de negocio:** Para cada usuario, ¿cuál fue su última reproducción?

**Paso 1.** Para cada fila `r` de la consulta externa, la subconsulta busca la fecha máxima **de ese mismo usuario** (`r2.usuario_id = r.usuario_id`).
**Paso 2.** Solo se quedan las filas cuya fecha coincide con esa fecha máxima.

```sql
SELECT u.nombre_usuario, r.fecha_hora, c.titulo
FROM dbo.reproducciones AS r
JOIN dbo.usuarios AS u ON u.usuario_id = r.usuario_id
LEFT JOIN dbo.canciones AS c ON c.cancion_id = r.cancion_id
WHERE r.fecha_hora = (
    SELECT MAX(r2.fecha_hora)
    FROM dbo.reproducciones AS r2
    WHERE r2.usuario_id = r.usuario_id
)
ORDER BY r.fecha_hora;
```
![alt text](img/img5.png)
> `vale_indie` no aparece porque no tiene reproducciones. Conceptualmente, la subconsulta se evalúa una vez por cada fila externa; el optimizador suele reescribirla de forma eficiente, pero en tablas grandes conviene revisar el plan de ejecución (lo veremos en la Sesión 13).
> 

## Ejemplo 6. `EXISTS`

**Pregunta de negocio:** ¿qué artistas han publicado al menos una canción en 2026?

```sql
SELECT a.nombre, a.pais
FROM dbo.artistas AS a
WHERE EXISTS (
    SELECT 1
    FROM dbo.canciones AS c
    WHERE c.artista_id = a.artista_id
      AND c.fecha_lanzamiento >= '2026-01-01'
)
ORDER BY a.nombre;
```
![alt text](img/img6.png)
## Ejemplo 7. La trampa de `NOT IN` con valores `NULL`

**Pregunta de negocio:** ¿Qué canciones del catálogo no se han reproducido nunca?

**Paso 1.** El primer intento con `NOT IN`:

```sql
SELECT cancion_id, titulo
FROM dbo.canciones
WHERE cancion_id NOT IN (SELECT cancion_id FROM dbo.reproducciones);
```
![alt text](img/img7-1.png)

**Paso 2.** Entender por qué. La subconsulta devuelve también los `NULL` de los anuncios. `NOT IN (101, 103, NULL, ...)` equivale a `cancion_id <> 101 AND cancion_id <> 103 AND cancion_id <> NULL ...`, y cualquier comparación con `NULL` da `UNKNOWN`. Como la condición completa nunca llega a ser `TRUE`, no se devuelve ninguna fila.

**Paso 3.** La versión correcta con `NOT EXISTS`, que no se ve afectada por los `NULL`:

```sql
SELECT c.cancion_id, c.titulo
FROM dbo.canciones AS c
WHERE NOT EXISTS (
    SELECT 1
    FROM dbo.reproducciones AS r
    WHERE r.cancion_id = c.cancion_id
);
```
![alt text](img/img7-2.png)

## Ejemplo 8. `NOT EXISTS` como anti-join para la carga incremental

**Contexto de ingeniería de datos:** el lote del 21/09 está en `stg_reproducciones`. La app reenvía a veces filas que ya se cargaron (las 32 y 33). Hay que cargar solo las nuevas y que la carga pueda repetirse sin duplicar.

**Paso 1.** Identificar las filas del staging que aún no están en destino:

```sql
SELECT s.reproduccion_id, s.usuario_id, s.cancion_id, s.fecha_hora
FROM dbo.stg_reproducciones AS s
WHERE NOT EXISTS (
    SELECT 1
    FROM dbo.reproducciones AS r
    WHERE r.reproduccion_id = s.reproduccion_id
)
ORDER BY s.reproduccion_id;
```
**Paso 2.** Convertir esa consulta en la carga:

```sql
INSERT INTO dbo.reproducciones
    (reproduccion_id, usuario_id, cancion_id, fecha_hora, segundos_escuchados, dispositivo, tipo_contenido)
SELECT s.reproduccion_id, s.usuario_id, s.cancion_id, s.fecha_hora,
       s.segundos_escuchados, s.dispositivo, s.tipo_contenido
FROM dbo.stg_reproducciones AS s
WHERE NOT EXISTS (
    SELECT 1
    FROM dbo.reproducciones AS r
    WHERE r.reproduccion_id = s.reproduccion_id
);
```
![alt text](img/img8-2.png)

# Parte 2. CTE
## Ejemplo 9. CTE simple

**Pregunta de negocio:** ¿Cuáles son las 3 canciones con más reproducciones válidas?

**Paso 1.** La CTE `validas` aplica la regla de negocio (canción y al menos 30 segundos).
**Paso 2.** La consulta final cuenta por canción y se queda con las 3 primeras.

```sql
WITH validas AS (
    SELECT cancion_id
    FROM dbo.reproducciones
    WHERE tipo_contenido = N'Canción'
      AND segundos_escuchados >= 30
)
SELECT TOP (3) c.titulo, COUNT(*) AS reproducciones_validas
FROM validas AS v
JOIN dbo.canciones AS c ON c.cancion_id = v.cancion_id
GROUP BY c.titulo
ORDER BY reproducciones_validas DESC, c.titulo;
```
![alt text](img/img9.png)
La misma lógica que la CTE, pero con tabla derivada (Ejemplo 4 reescrito):

```sql
SELECT TOP (3) c.titulo, COUNT(*) AS reproducciones_validas
FROM (
    SELECT cancion_id
    FROM dbo.reproducciones
    WHERE tipo_contenido = N'Canción'
      AND segundos_escuchados >= 30
) AS v
JOIN dbo.canciones AS c ON c.cancion_id = v.cancion_id
GROUP BY c.titulo
ORDER BY reproducciones_validas DESC, c.titulo;
```
![alt text](img/img9-2.png)
### Ejemplo 10. CTE encadenadas como pipeline

**Pregunta de negocio:** ¿Cuántos minutos válidos se han escuchado por género?

La consulta se escribe como un pequeño pipeline: **limpiar → enriquecer → agregar**.

```sql
WITH limpias AS (          -- 1. Limpiar: solo reproducciones válidas
    SELECT cancion_id, segundos_escuchados
    FROM dbo.reproducciones
    WHERE tipo_contenido = N'Canción'
      AND segundos_escuchados >= 30
),
enriquecidas AS (          -- 2. Enriquecer: añadir el género
    SELECT l.segundos_escuchados, g.nombre AS genero
    FROM limpias AS l
    JOIN dbo.canciones AS c ON c.cancion_id = l.cancion_id
    JOIN dbo.generos   AS g ON g.genero_id  = c.genero_id
),
agregadas AS (             -- 3. Agregar: totales por género
    SELECT genero,
           COUNT(*) AS reproducciones,
           CAST(SUM(segundos_escuchados) / 60.0 AS decimal(6,1)) AS minutos
    FROM enriquecidas
    GROUP BY genero
)
SELECT genero, reproducciones, minutos
FROM agregadas
ORDER BY minutos DESC, genero;
```
![alt text](img/img10.png)


La misma lógica que la CTE, pero con tablas derivadas anidadas:

```sql
SELECT e.genero,
       COUNT(*) AS reproducciones,
       CAST(SUM(e.segundos_escuchados) / 60.0 AS decimal(6,1)) AS minutos
FROM (
    -- Equivalente a CTE "enriquecidas"
    SELECT l.segundos_escuchados, g.nombre AS genero
    FROM (
        -- Equivalente a CTE "limpias"
        SELECT cancion_id, segundos_escuchados
        FROM dbo.reproducciones
        WHERE tipo_contenido = N'Canción'
          AND segundos_escuchados >= 30
    ) AS l
    JOIN dbo.canciones AS c ON c.cancion_id = l.cancion_id
    JOIN dbo.generos   AS g ON g.genero_id  = c.genero_id
) AS e
GROUP BY e.genero
ORDER BY minutos DESC, e.genero;
```

![alt text](img/img10-2.png)

## Ejemplo 11. CTE recursiva: árbol de géneros

**Pregunta de negocio:** mostrar el árbol completo de géneros con su nivel de profundidad y su ruta.

**Paso 1. Ancla:** el género raíz, el que no tiene padre (`Música`), con nivel 0.
**Paso 2. Miembro recursivo:** los géneros cuyo padre ya está en la CTE, con nivel + 1 y la ruta ampliada.
**Paso 3.** La recursión termina cuando una vuelta no encuentra más hijos.

```sql
WITH arbol AS (
    SELECT genero_id, nombre, genero_padre_id,
           0 AS nivel,
           CAST(nombre AS nvarchar(200)) AS ruta
    FROM dbo.generos
    WHERE genero_padre_id IS NULL

    UNION ALL

    SELECT g.genero_id, g.nombre, g.genero_padre_id,
           a.nivel + 1,
           CAST(a.ruta + N' > ' + g.nombre AS nvarchar(200))
    FROM dbo.generos AS g
    JOIN arbol AS a ON g.genero_padre_id = a.genero_id
)
SELECT genero_id, nombre, nivel, ruta
FROM arbol
ORDER BY ruta;
```
![alt text](img/img11.png)

## Ejemplo 12. CTE recursiva combinada con agregación

**Pregunta de negocio:** ¿cuántas reproducciones válidas tiene cada género principal, **contando todos sus subgéneros**? Por ejemplo, Urbano debe sumar Reguetón, Trap, Hip Hop y también Dembow, que cuelga de Reguetón.

**Paso 1. Ancla:** los géneros principales (hijos directos de la raíz). Cada uno se guarda como su propia raíz (`raiz_id`).
**Paso 2. Miembro recursivo:** los descendientes heredan el `raiz_id` de su antepasado.
**Paso 3.** Se unen canciones y reproducciones y se agrupa por la raíz.

```sql
WITH arbol AS (
    SELECT genero_id, genero_id AS raiz_id
    FROM dbo.generos
    WHERE genero_padre_id = (SELECT genero_id FROM dbo.generos WHERE genero_padre_id IS NULL)

    UNION ALL

    SELECT g.genero_id, a.raiz_id
    FROM dbo.generos AS g
    JOIN arbol AS a ON g.genero_padre_id = a.genero_id
)
SELECT gr.nombre AS genero_principal,
       COUNT(r.reproduccion_id) AS reproducciones_validas
FROM arbol AS a
JOIN dbo.generos AS gr ON gr.genero_id = a.raiz_id
LEFT JOIN dbo.canciones AS c ON c.genero_id = a.genero_id
LEFT JOIN dbo.reproducciones AS r
       ON r.cancion_id = c.cancion_id
      AND r.tipo_contenido = N'Canción'
      AND r.segundos_escuchados >= 30
GROUP BY gr.nombre
ORDER BY reproducciones_validas DESC;
```
![alt text](img/img12.png)
## Ejemplo 13. CTE recursiva para generar fechas y `MAXRECURSION`

**Pregunta de negocio:** reproducciones de canciones por día entre el 14/09 y el 22/09, **incluidos los días sin actividad**.

Si agrupamos directamente la tabla `reproducciones`, los días sin datos no aparecen. La solución es generar primero la lista completa de días y después unirla con `LEFT JOIN`.

```sql
WITH dias AS (
    SELECT CAST('2026-09-14' AS date) AS dia
    UNION ALL
    SELECT DATEADD(DAY, 1, dia)
    FROM dias
    WHERE dia < '2026-09-22'
)
SELECT d.dia, COUNT(r.reproduccion_id) AS reproducciones
FROM dias AS d
LEFT JOIN dbo.reproducciones AS r
       ON CAST(r.fecha_hora AS date) = d.dia
      AND r.tipo_contenido = N'Canción'
GROUP BY d.dia
ORDER BY d.dia
OPTION (MAXRECURSION 400);
```
![alt text](img/img13.png)
## Ejemplo 14. CTE frente a subconsulta: reutilizar un resultado

**Pregunta de negocio:** ¿Qué usuarios han escuchado más segundos de música que la media de los usuarios?

La lógica “segundos totales por usuario” se necesita **dos veces**: para listar a cada usuario y para calcular la media. Con una CTE se escribe una sola vez.

```sql
WITH totales AS (
    SELECT usuario_id, SUM(segundos_escuchados) AS segundos
    FROM dbo.reproducciones
    WHERE tipo_contenido = N'Canción'
    GROUP BY usuario_id
)
SELECT u.nombre_usuario,
       t.segundos,
       (SELECT AVG(segundos) FROM totales) AS media_usuarios
FROM totales AS t
JOIN dbo.usuarios AS u ON u.usuario_id = t.usuario_id
WHERE t.segundos > (SELECT AVG(segundos) FROM totales)
ORDER BY t.segundos DESC;
```
![alt text](img/img14.png)
