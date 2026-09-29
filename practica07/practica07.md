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

```

## Ejercicio 19

```sql

```

## Ejercicio 20

```sql

```

## Ejercicio 21

```sql

```

## Ejercicio 22

```sql

```

## Ejercicio 23

```sql

```

## Ejercicio 24

```sql

```

## Ejercicio 25

```sql

```

## Ejercicio 26

```sql

```

## Ejercicio 27

```sql

```

## Ejercicio 28

```sql

```

## Ejercicio 29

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
