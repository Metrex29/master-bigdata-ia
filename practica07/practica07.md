# Practica 07 - Caso de Estudio SonoraDB

## Paso 1. Comprobar la versión del motor

![alt text](img\img1.png)

## Paso 2. Crear la base de datos con nivel de compatibilidad 170

![alt text](img\img2.png)

(nivel de compatibilidad signfica, que SonoraDB opera bajo las reglas, sintaxis y optimizaciones del motor de SQL Server 2025 (o Azure SQL Database equivalente))

## Paso 3. Crear las tablas con sus claves primarias y foráneas

![alt text](img/img3.png)

### comprobamos las claves creadas.
![alt text](img/img4.png)

## Paso 4. Cargar los datos

![alt text](img/img5.png)

## Paso 5. Verificar la carga

![alt text](img/img6.png)

# 1. Exploración de la base de datos

## Ejercicio 1

Comprueba que trabajas con SQL Server 2025 y que `SonoraDB` tiene el nivel de compatibilidad correcto. En una sola consulta, muestra la versión principal del motor (`SERVERPROPERTY`) y el nivel de compatibilidad de `SonoraDB` (`sys.databases`).

```sql
SELECT @@version AS version_principal,
       compatibility_level
FROM   sys.databases
WHERE  name = N'SonoraDB';
GO
```

![alt text](img/ejer1.png)

## Ejercicio 2
Lista los nombres de las tablas de usuario de SonoraDB usando la vista de catálogo sys.tables, ordenados alfabéticamente.

```sql
SELECT   name
FROM     sys.tables
ORDER BY name ASC;
```

![alt text](img/ejer2.png)

## Ejercicio 3
Usando INFORMATION_SCHEMA.COLUMNS, muestra las columnas de la tabla reproducciones con su tipo de dato, su longitud máxima y si admiten nulos, en el orden en que están definidas.
```sql
SELECT COLUMN_NAME,
       DATA_TYPE,
       CHARACTER_MAXIMUM_LENGTH,
       IS_NULLABLE
FROM   INFORMATION_SCHEMA.COLUMNS
where TABLE_NAME = 'reproducciones'
ORDER BY ORDINAL_POSITION ASC;
```
![alt text](img/ejer3.png)

# 2. Consultas básicas: SELECT, WHERE y ORDER BY

## Ejercicio 4
Muestra el nombre de usuario, el plan y la fecha de alta de los usuarios de España (ES), del más antiguo al más reciente.

```sql
SELECT   nombre_usuario,
         plan_suscripcion,
         fecha_alta
FROM     dbo.usuarios
WHERE    pais = 'ES'
ORDER BY fecha_alta ASC;
```
![alt text](img/ejer4.png)

## Ejercicio 5
El equipo editorial busca canciones lanzadas en 2026 que duren entre 170 y 200 segundos (ambos incluidos) para una playlist de radio. Muestra título, duración y fecha de lanzamiento, ordenadas por fecha. Filtra el año con un rango de fechas, sin aplicar funciones sobre la columna.
```sql
SELECT   titulo, duracion_seg, fecha_lanzamiento
from dbo.canciones
where fecha_lanzamiento between '2026-01-1' and '2026-12-31'
and duracion_seg BETWEEN 170 AND 200
order by fecha_lanzamiento asc
```
![alt text](img/ejer5.png)

## Ejercicio 6
Obtén los usuarios cuyo nombre de usuario contiene un guion bajo (_), ordenados alfabéticamente. Antes de escribir la solución correcta, prueba LIKE '%_%' y explica por qué devuelve los 8 usuarios.

### Porque el guin bajo actua como carater especial y significa que al menos tenga algun caracter.

```sql
SELECT   nombre_usuario
FROM     dbo.usuarios
WHERE    nombre_usuario LIKE '%[_]%'
ORDER BY nombre_usuario ASC;
```

![alt text](img/ejer6.png)

## Ejercicio 7
¿Desde qué dispositivos se han hecho reproducciones? Muestra cada dispositivo una sola vez, ordenado alfabéticamente.

```sql
SELECT   distinct dispositivo
FROM     dbo.reproducciones
order by dispositivo asc
```

![alt text](img/ejer7.png)

## Ejercicio 8

Lista las reproducciones que corresponden a anuncios filtrando por la columna cancion_id. Muestra el id de reproducción, el usuario y la fecha y hora. Comprueba también qué devuelve la condición cancion_id = NULL y explica el resultado.

```sql
select reproduccion_id,usuario_id,fecha_hora
from dbo.reproducciones
WHERE cancion_id IS NULL;
```
![alt text](img/ejer8.png)

## Ejercicio 9 
Obtén las 2 reproducciones con más segundos escuchados, pero incluyendo cualquier otra que empate con la última. Muestra id de reproducción, usuario, canción y segundos escuchados.
```sql
select  top(2) with ties reproduccion_id,usuario_id,cancion_id,segundos_escuchados
from dbo.reproducciones
order by segundos_escuchados desc

```
![alt text](img/ejer9.png)

## Ejercicio 10
La app muestra el catálogo en páginas de 5 canciones ordenadas por título. Obtén los títulos de la página 2 con OFFSET ... FETCH.

```sql
select titulo from dbo.canciones
order by titulo asc
offset 5 rows
fetch next 5 rows only
```
![alt text](img/ejer10.png)

# 3. Expresiones y funciones

## Ejercicio 11

Clasifica las canciones de Nébula (artista 5) por duración: Corta si dura menos de 180 segundos, Media si dura entre 180 y 240 (ambos incluidos) y Larga si dura más de 240. Ordena por título.

```sql
select titulo, duracion_seg, 
CASE 
        WHEN duracion_seg < 180 THEN 'Corta'
        WHEN duracion_seg BETWEEN 180 AND 240 THEN 'Media'
        ELSE 'Larga'
    END AS categoria
from dbo.canciones
where artista_id = 5
```

![alt text](img/ejer11.png)

## Ejercicio 12
Para la ficha de artista de la app, genera una etiqueta con el formato Nombre (PAÍS) y la longitud del nombre en caracteres. Resuélvelo con CONCAT y después con el operador ||, novedad de SQL Server 2025. Ordena por nombre.

```sql
SELECT nombre,
       concat(nombre, '(', pais, ')') AS etiqueta,
       len(nombre) AS longitud
FROM   dbo.artistas;



```
![alt text](img/ejer12.png)

## Ejercicio 13
Calcula la antigüedad en días de cada usuario a fecha de 24/09/2026, ordenados de más a menos antiguo.

```sql
SELECT nombre_usuario,
       fecha_alta,
       datediff(day, fecha_alta, ' 2026-09-24') AS dias_antiguedad
FROM   dbo.usuarios;
```
![alt text](img/ejer13.png)
## Ejercicio 14
Para las reproducciones del usuario 3, separa fecha_hora en dos columnas: la fecha (date) y la hora sin fracciones de segundo (time(0)). Muestra también los segundos escuchados. Ordena por fecha y hora.

```sql
ELECT reproduccion_id,
       CAST (fecha_hora AS DATE) AS fecha,
       CAST (fecha_hora AS TIME (0))
FROM   dbo.reproducciones
where usuario_id = 3
```
![alt text](img/ejer14.png)

# 4. Funciones de agregación, GROUP BY y HAVING

## Ejercicio 15
Obtén un resumen del catálogo: número de canciones, duración mínima, duración máxima y duración media. Calcula la media dos veces, sobre la columna tal cual y forzando decimales, y explica la diferencia.

```sql
SELECT count(*) as num_canciones,
	min(duracion_seg) as duracion_min,
	max(duracion_seg) as duracion_max,
	avg(duracion_seg) as media_entera,
	-- para la media con decimales esa asi
	avg(duracion_seg *1.0) as media_decimal

from dbo.canciones
```
![alt text](img/ejer15.png)

## Ejercicio 16
Sobre la tabla reproducciones, calcula en una sola consulta: COUNT(*), COUNT(cancion_id), el número de canciones distintas reproducidas y el número de usuarios distintos. Explica por qué las dos primeras cifras no coinciden.

```sql
select count(*) as total_filas,
	count(cancion_id) as con_cancion,
	-- Elimina los duplicados de cancion_id, ignora los nulos y cuenta cuántos quedan
	count(DISTINCT cancion_id) as canciones_distintas,
	count(DISTINCT usuario_id) as usuarios_distintos

from dbo.reproducciones
```
![alt text](img/ejer16.png)

## Ejercicio 17
Para cada dispositivo, obtén el número de reproducciones (de cualquier tipo), el total de segundos y el total de minutos con un decimal. Ordena por número de reproducciones de mayor a menor.

```sql
SELECT   dispositivo,
         count(*) AS reproducciones,
         sum(segundos_escuchados) AS duracion_seg,
         -- -- decimal(10, 1) = 10 dígitos en total y 1 decimal (ej: 123456789.0)
         CAST (sum(segundos_escuchados) / 60.0 AS DECIMAL (10, 1))
FROM     dbo.reproducciones
GROUP BY dispositivo;
```

## Ejercicio 18
Usando la clasificación del Ejercicio 11 (Corta, Media, Larga) sobre todo el catálogo, obtén cuántas canciones hay en cada categoría y su duración media. Ordena por número de canciones descendente y por categoría.
```sql
SELECT   CASE WHEN duracion_seg < 180 THEN 'Corta' WHEN duracion_seg BETWEEN 180 AND 240 THEN 'Media' WHEN duracion_seg > 240 THEN 'Larga' END AS categoria,
         count(*) AS num_canciones,
         AVG(duracion_seg) AS duracion_media
FROM     dbo.canciones
GROUP BY CASE WHEN duracion_seg < 180 THEN 'Corta' WHEN duracion_seg BETWEEN 180 AND 240 THEN 'Media' WHEN duracion_seg > 240 THEN 'Larga' END
ORDER BY num_canciones DESC, categoria ASC;
```
![alt text](img/ejer18.png)
## Ejercicio 19
Marketing busca "superoyentes": usuarios con más de 3 reproducciones de tipo Canción y más de 800 segundos escuchados en total. Muestra el nombre de usuario, el número de reproducciones y los segundos. Ordena por segundos de mayor a menor.
```sql
SELECT u.nombre_usuario,
       count(*) AS reproducciones,
       sum(r.segundos_escuchados) AS segundos
FROM   dbo.usuarios AS u
       INNER JOIN
       dbo.reproducciones AS r
       ON u.usuario_id = r.usuario_id
    where r.tipo_contenido = 'Canción'
    group by u.usuario_id, u.nombre_usuario
    having count(*) > 3
    and sum(r.segundos_escuchados) > 800
```
![alt text](img/ejer19.png)

## Ejercicio 20
Obtén el número de reproducciones por plan de suscripción y tipo de contenido. Ordena por plan y tipo.
```sql
SELECT   u.plan_suscripcion,
         r.tipo_contenido,
         count(*) AS reproducciones
FROM     dbo.usuarios AS u
         INNER JOIN
         dbo.reproducciones AS r
         ON u.usuario_id = r.usuario_id
GROUP BY u.plan_suscripcion, r.tipo_contenido
ORDER BY u.plan_suscripcion, r.tipo_contenido;
```
![alt text](img/ejer20.png)

# 5. JOIN y UNION

## Ejercicio 21
Lista las canciones de artistas españoles con el nombre del artista y el nombre del género de la canción. Ordena por artista y título.
```sql
SELECT a.nombre,
       c.titulo,
       g.nombre
FROM   dbo.artistas AS a
       INNER JOIN
       dbo.canciones AS c
       ON a.artista_id = c.artista_id
       INNER JOIN
       dbo.generos AS g
       ON g.genero_id = a.genero_id
       where a.pais = 'ES'
    order by a.nombre asc
            
```
![alt text](img/ejer21.png)
## Ejercicio 22
Muestra la actividad del 16/09/2026 con INNER JOIN: hora, usuario, título y artista, ordenada por fecha y hora. Filtra el día con un rango de fechas.
```sql
SELECT r.fecha_hora,
       u.nombre_usuario,
       c.titulo,
       a.nombre AS artista
FROM   dbo.reproducciones AS r
       INNER JOIN
       dbo.usuarios AS u
       ON r.usuario_id = u.usuario_id
       INNER JOIN
       dbo.canciones AS c
       ON r.cancion_id = c.cancion_id
       INNER JOIN
       dbo.artistas AS a
       ON a.artista_id = c.artista_id
WHERE  r.fecha_hora >= '2026-09-16' and
 r.fecha_hora <= '2026-09-17';

```
![alt text](img/ejer22.png)
## Ejercicio 23
Ese día hubo 7 reproducciones, pero el Ejercicio 22 solo devuelve 6. Explica qué fila falta y por qué. Reescribe la consulta para que aparezcan todas, mostrando (Anuncio) en el título y - en el artista cuando no haya canción.
```sql
SELECT r.fecha_hora,
       u.nombre_usuario, 
       isnull(c.titulo,'(Anuncio)') as titulo,
        isnull(a.nombre,'-') AS artista
FROM   dbo.reproducciones AS r
       INNER JOIN
       dbo.usuarios AS u
       ON r.usuario_id = u.usuario_id
       left JOIN
       dbo.canciones AS c
       ON r.cancion_id = c.cancion_id
       left JOIN
       dbo.artistas AS a
       ON a.artista_id = c.artista_id
WHERE  r.fecha_hora >= '2026-09-16' and
 r.fecha_hora <= '2026-09-17';

 /*
REGLA DE LOS JOINS (Ejemplo McDonald's)

- INNER JOIN (El estricto): Exige que haya datos cruzados. Si un ticket (reproducción) no tiene hamburguesa (canción, porque es un anuncio), tira el ticket entero a la basura[cite: 1].

- LEFT JOIN (El lógico): Guarda TODOS los tickets de la tabla principal (reproducciones)[cite: 1]. Si un ticket no tiene hamburguesa, simplemente deja ese hueco vacío (NULL), pero NO borra el ticket.

- ISNULL(columna, 'texto'): Es como coger un rotulador y tachar el hueco vacío (NULL) escribiendo '(Anuncio)' para que el jefe sepa qué ha pasado[cite: 1].
*/
```
![alt text](img/ejer23.png)
## Ejercicio 24
Con LEFT JOIN e IS NULL, obtén los usuarios que no tienen ninguna reproducción. Muestra el nombre de usuario, el plan y la fecha de alta.
```sql
select u.nombre_usuario,
		u.plan_suscripcion,
		u.fecha_alta
from dbo.usuarios as u
left join
dbo.reproducciones as r
on u.usuario_id = r.usuario_id
where r.reproduccion_id is NULL;
```
![alt text](img/ejer24.png)
## Ejercicio 25
Obtén el número de reproducciones de cada artista, incluidos los que no tienen ninguna. Ordena por reproducciones descendente y por nombre. Después cambia el conteo a COUNT(*) y explica por qué Sara Cometa pasa a tener 1.
```sql
select a.nombre,
count(*) as reproduccion
from dbo.artistas as a
left join
dbo.canciones as c
on a.artista_id = c.artista_id
left join 
dbo.reproducciones as r
on r.cancion_id = c.cancion_id
group by a.nombre
```
![alt text](img/ejer25-1.png)
![alt text](img/ejer25-2.png)
## Ejercicio 26
Con un self join sobre empleados, muestra cada empleado con su puesto y el nombre de su jefe directo. Para quien no tiene jefe, muestra (sin jefe). Ordena por id de empleado.
```sql
select
e1.nombre,
e1.puesto,
ISNULL(e2.nombre, '(sin jefe)') AS jefe
from empleados as e1
left join
dbo.empleados as e2
on e1.jefe_id = e2.empleado_id
order by e1.empleado_id
```
![alt text](img/ejer26.png)

## Ejercicio 27
Obtén los géneros (de la canción) con más de 3 reproducciones válidas, con el número de reproducciones y los minutos escuchados con un decimal. Ordena por reproducciones descendente.
```sql
SELECT   g.nombre,
         count(*) AS reproducciones_validas,
         round(sum(r.segundos_escuchados) / 60, 1) AS minutos
FROM     dbo.generos AS g
         INNER JOIN
         dbo.canciones AS c
         ON g.genero_id = c.genero_id
         INNER JOIN
         dbo.reproducciones AS r
         ON c.cancion_id = r.cancion_id
WHERE    r.tipo_contenido = 'Canción'
         AND r.segundos_escuchados >= 30
GROUP BY g.nombre
HAVING   COUNT(*) > 3
ORDER BY reproducciones_validas DESC;
```
![alt text](img/ejer27.png)
## Ejercicio 28
Sonora quiere saber en qué países tiene presencia, ya sea por artistas o por usuarios. Obtén la lista de países sin repetir, ordenada. Después cambia a UNION ALL, cuenta las filas y explica la diferencia.
### Diferencia entre UNION y UNION ALL

Piensa que estás juntando dos listas de pedidos del McDonald's:

* **`UNION` (La lista limpia):** Junta las dos listas y **borra los repetidos**. En tu ejercicio, te devuelve solo los **6 países únicos** (AR, CO, DE, ES, MX, PR) donde Sonora tiene presencia[cite: 1].
* **`UNION ALL` (La pila de tickets):** Junta las listas **manteniendo todos los repetidos**. Como tienes 9 artistas y 8 usuarios, al apilarlos te salen las **17 filas** en total[cite: 1].
```sql
SELECT pais FROM dbo.artistas
UNION
SELECT pais FROM dbo.usuarios
ORDER BY pais;
```
![alt text](img/ejer28-1.png)
![alt text](img/ejer28-2.png)
# 6. DDL: crear y modificar tablas
## Ejercicio 29
Crea la tabla dbo.playlists con estas columnas y restricciones. Da nombre explícito a cada restricción.
```sql

```

## Ejercicio 30

```sql

```

## Ejercicio 31

```sql

```

## Ejercicio 32

```sql

```

## Ejercicio 33

```sql

```

## Ejercicio 34

```sql

```

## Ejercicio 35

```sql

```

## Ejercicio 36

```sql

```

## Ejercicio 37

```sql

```

## Ejercicio 38

```sql

```

## Ejercicio 39

```sql

```
