## Ejercicio 1
El sello de Luna Roja quiere saber qué canciones del catálogo duran más que la canción más larga de Luna Roja. Resuélvelo con una subconsulta escalar que obtenga esa duración máxima a partir del **nombre** del artista. Ordena de mayor a menor duración.
```sql
select c.titulo, c.duracion_seg
from canciones as c where c.duracion_seg > (
select max(c2.duracion_seg)
from canciones as c2
join artistas as a on a.artista_id = c2.artista_id
where a.nombre = 'Luna Roja'
)
order by c.duracion_seg desc
```
![alt text](imgEjercicios/image.png)
## Ejercicio 2
El equipo de producto está diseñando una nueva interfaz para televisores. Obtén, con una subconsulta de lista (`IN`), los títulos de las canciones que se han reproducido alguna vez desde un dispositivo `Smart TV`. Ordena alfabéticamente.
```sql
select c.titulo from canciones as c
where c.cancion_id in (
-- usamos distinct para evitar duplicados.
select distinct r.cancion_id from reproducciones as r
where r.dispositivo = 'Smart TV')
```
![alt text](imgEjercicios/image-1.png)
## Ejercicio 3
El equipo de catálogo necesita detectar artistas fichados que todavía no tienen ninguna canción publicada. Resuélvelo con NOT EXISTS.
```sql
select a.nombre from artistas as a
where not exists
(
-- se pone 1 por convencion
select 1 from canciones as c where
c.artista_id = a.artista_id
)
```
![alt text](imgEjercicios/image-2.png)

## Ejercicio 4
El equipo comercial quiere ofrecer un descuento en Premium a los usuarios que han escuchado al menos un anuncio. Obtén su nombre de usuario y su plan con EXISTS. Ordena por nombre de usuario.
```sql
select u.nombre_usuario, u.plan_suscripcion from usuarios as u
where exists
(
select 1 from reproducciones as r
where r.usuario_id = u.usuario_id
and plan_suscripcion = 'Free'
AND r.tipo_contenido = N'Anuncio'
)
```
![alt text](imgEjercicios/image-3.png)


## Ejercicio 5
Obtén los usuarios con 4 o más reproducciones válidas, mostrando cuántas tienen. Resuélvelo dos veces: primero con una tabla derivada en FROM y después reescríbelo con una CTE. Ordena por número de reproducciones descendente y, en caso de empate, por nombre de usuario.
```sql
select u.nombre_usuario, t.reproducciones_validas
from (select r.usuario_id, count(*) as reproducciones_validas
from reproducciones as r where r.tipo_contenido = 'Canción'
and r.segundos_escuchados >= 30
group by r.usuario_id) as t
join usuarios as u ON u.usuario_id = t.usuario_id
WHERE t.reproducciones_validas >= 4
```
Reescríbelo con CTE:
```sql
with cta as(
SELECT   r.usuario_id,
                 count(*) AS reproducciones_validas
        FROM     reproducciones AS r
        WHERE    r.tipo_contenido = 'Canción'
                 AND r.segundos_escuchados >= 30
        GROUP BY r.usuario_id)
SELECT u.nombre_usuario,
       t.reproducciones_validas
FROM   cta AS t
       INNER JOIN
       usuarios AS u
       ON u.usuario_id = t.usuario_id
WHERE  t.reproducciones_validas >= 4;

```
![alt text](imgEjercicios/image-4.png)
## Ejercicio 6

```sql
with cte as(
select reproduccion_id, cancion_id
from reproducciones
)
select c.titulo, r.reproduccion_id
from canciones as c
join cte as r on c.cancion_id = r.cancion_id
```

## Ejercicio 7
Un compañero ha escrito esta consulta para encontrar las canciones que ningún usuario Free ha escuchado nunca, pero devuelve 0 filas:
```sql
SELECT c.titulo
FROM dbo.canciones as c
WHERE  not exists (
    SELECT 1
    FROM dbo.reproducciones AS r
    JOIN dbo.usuarios AS u ON u.usuario_id = r.usuario_id
    WHERE u.plan_suscripcion = N'Free'
    AND r.cancion_id = c.cancion_id
);
```
![alt text](imgEjercicios/image-5.png)
## Ejercicio 8
La tabla stg_usuarios contiene el último lote de altas. Algunos usuarios ya existen en usuarios. Primero, escribe la consulta que identifica los usuarios del staging que aún no están cargados. Después, conviértela en un INSERT ... SELECT idempotente y comprueba que una segunda ejecución no inserta nada.
```sql
select usuario_id, nombre_usuario, plan_suscripcion
from stg_usuarios as s where not exists(
select 1 from usuarios as u
where u.usuario_id = s.usuario_id)
```
![alt text](imgEjercicios/image-6.png)
```sql
INSERT INTO dbo.usuarios (
    usuario_id,
    nombre_usuario,
    plan_suscripcion,
    fecha_alta,
    email,
    pais
)
SELECT usuario_id,
       nombre_usuario,
       plan_suscripcion,
       GETDATE(),
       email,
       pais
FROM   stg_usuarios AS s
WHERE  NOT EXISTS (SELECT 1
                   FROM   usuarios AS u
                   WHERE  u.usuario_id = s.usuario_id);
```

![alt text](imgEjercicios/image-7.png)
## Ejercicio 9
El equipo de finanzas quiere saber cuánta música válida se consume según el país del usuario y su plan. Escribe un pipeline de tres CTE encadenadas (limpiar → enriquecer → agregar) que devuelva el país, el plan, el número de reproducciones válidas y los minutos escuchados con un decimal. Ordena por minutos de mayor a menor.
```sql
WITH limpias AS (
    -- 1. Limpiar: filtramos solo las reproducciones válidas
    SELECT 
        usuario_id, 
        segundos_escuchados
    FROM dbo.reproducciones
    WHERE tipo_contenido = N'Canción' 
      AND segundos_escuchados >= 30
),
enriquecidas AS (
    -- 2. Enriquecer: añadimos el país y el plan cruzando con la tabla usuarios
    SELECT 
        u.pais, 
        u.plan_suscripcion, 
        l.segundos_escuchados
    FROM limpias AS l
    JOIN dbo.usuarios AS u ON l.usuario_id = u.usuario_id
),
agregadas AS (
    -- 3. Agregar: calculamos los totales agrupando por país y plan
    SELECT 
        pais, 
        plan_suscripcion, 
        COUNT(*) AS reproducciones,
        CAST(SUM(segundos_escuchados) / 60.0 AS decimal(6,1)) AS minutos
    FROM enriquecidas
    GROUP BY pais, plan_suscripcion
)
-- Consulta principal
SELECT 
    pais, 
    plan_suscripcion, 
    reproducciones, 
    minutos
FROM agregadas
ORDER BY minutos DESC;
```

## Ejercicio 10
Recursos Humanos necesita el organigrama completo de Sonora. Con una CTE recursiva sobre empleados, muestra el nombre, el puesto, el nivel (el CEO es nivel 0) y la ruta desde el CEO con el formato Irene Salas > Tomás Vidal > .... Ordena por la ruta.
```sql
WITH organigrama AS (
    -- 1. Caso base (Ancla): Buscamos al CEO, que es quien no tiene jefe (jefe_id IS NULL)
    SELECT 
        empleado_id,
        nombre,
        puesto,
        0 AS nivel,
        CAST(nombre AS nvarchar(200)) AS ruta
    FROM dbo.empleados
    WHERE jefe_id IS NULL
    
    UNION ALL
    
    -- 2. Paso recursivo: Añadimos a los empleados cuyo jefe ya está en el organigrama
    SELECT 
        e.empleado_id,
        e.nombre,
        e.puesto,
        o.nivel + 1,
        CAST(o.ruta + ' > ' + e.nombre AS nvarchar(200))
    FROM dbo.empleados AS e
    JOIN organigrama AS o ON e.jefe_id = o.empleado_id
)
-- 3. Consulta principal
SELECT 
    nombre,
    puesto,
    nivel,
    ruta
FROM organigrama
ORDER BY ruta;
```
![alt text](imgEjercicios/image-8.png)
## Ejercicio 11
El equipo editorial prepara una playlist “Todo Urbano”. Obtén todas las canciones del género Urbano y de cualquiera de sus subgéneros, a cualquier profundidad, con su género concreto y su artista. La CTE recursiva debe partir del nombre del género, no de su id. Ordena por género y título.
```sql
WITH subgeneros_urbano AS (
    -- 1. Caso base (Ancla): Partimos explícitamente del nombre del género
    SELECT 
        genero_id,
        nombre AS genero
    FROM dbo.generos
    WHERE nombre = N'Urbano'
    
    UNION ALL
    
    -- 2. Paso recursivo: Obtenemos los descendientes iterativamente
    SELECT 
        g.genero_id,
        g.nombre AS genero
    FROM dbo.generos AS g
    JOIN subgeneros_urbano AS su ON g.genero_padre_id = su.genero_id
)
-- 3. Consulta principal: Cruzamos la jerarquía con las canciones y los artistas
SELECT 
    c.titulo,
    su.genero,
    a.nombre AS artista
FROM subgeneros_urbano AS su
JOIN dbo.canciones AS c ON c.genero_id = su.genero_id
JOIN dbo.artistas AS a ON c.artista_id = a.artista_id
ORDER BY su.genero, c.titulo;
```
![alt text](imgEjercicios/image-9.png)
## Ejercicio 12
El CTO, Tomás Vidal, quiere saber quién forma parte de su área, directa o indirectamente. Con una CTE recursiva que parta de Tomás Vidal, muestra el nombre, el puesto y el nivel relativo (sus subordinados directos son nivel 1). No incluyas al propio CTO. Ordena por nivel y nombre.
```sql
WITH equipo_cto AS (
    -- 1. Caso base (Ancla): Partimos explícitamente de Tomás Vidal indicando nivel 0
    SELECT 
        empleado_id,
        nombre,
        puesto,
        0 AS nivel
    FROM dbo.empleados
    WHERE nombre = N'Tomás Vidal'
    
    UNION ALL
    
    -- 2. Paso recursivo: Buscamos a los empleados que reportan a alguien de la CTE (nivel + 1)
    SELECT 
        e.empleado_id,
        e.nombre,
        e.puesto,
        eq.nivel + 1
    FROM dbo.empleados AS e
    JOIN equipo_cto AS eq ON e.jefe_id = eq.empleado_id
)
-- 3. Consulta principal: Excluimos al CTO (nivel 0) y mostramos sus subordinados
SELECT 
    nombre,
    puesto,
    nivel
FROM equipo_cto
WHERE nivel > 0
ORDER BY nivel, nombre;
```
![alt text](imgEjercicios/image-10.png)