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

- INNER JOIN (El estricto): Exige que haya datos cruzados. Si un ticket (reproducción) no tiene hamburguesa (canción, porque es un anuncio), tira el ticket entero a la basura.

- LEFT JOIN (El lógico): Guarda TODOS los tickets de la tabla principal (reproducciones). Si un ticket no tiene hamburguesa, simplemente deja ese hueco vacío (NULL), pero NO borra el ticket.

- ISNULL(columna, 'texto'): Es como coger un rotulador y tachar el hueco vacío (NULL) escribiendo '(Anuncio)' para que el jefe sepa qué ha pasado.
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

* **`UNION` (La lista limpia):** Junta las dos listas y **borra los repetidos**. En tu ejercicio, te devuelve solo los **6 países únicos** (AR, CO, DE, ES, MX, PR) donde Sonora tiene presencia.
* **`UNION ALL` (La pila de tickets):** Junta las listas **manteniendo todos los repetidos**. Como tienes 9 artistas y 8 usuarios, al apilarlos te salen las **17 filas** en total.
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
CREATE TABLE dbo.playlists (
    playlist_id INT IDENTITY (1, 1) NOT NULL,
    usuario_id INT NOT NULL,
    nombre NVARCHAR (100) NOT NULL,
    es_publica BIT CONSTRAINT DF_playlists_es_publica DEFAULT 0 NOT NULL,
    fecha_creacion DATETIME2 (0) CONSTRAINT DF_playlists_fecha_creacion DEFAULT SYSDATETIME() NOT NULL,

    CONSTRAINT PK_playlists PRIMARY KEY (playlist_id),
    CONSTRAINT FK_playlists_usuarios FOREIGN KEY (usuario_id) REFERENCES dbo.usuarios (usuario_id),
    CONSTRAINT UQ_playlists_usuario_nombre UNIQUE (usuario_id, nombre)
);
/* 
- IDENTITY(1,1): Clave autonumérica. SQL cuenta solo empezando en 1 Tú no insertas este dato.
- DEFAULT: Rellena el hueco automáticamente si tú no lo pones al insertar (ej: 0, o SYSDATETIME() para la hora actual).
- UNIQUE (col1, col2): Candado anti-duplicados. Bloquea que un mismo usuario tenga dos playlists con el mismo nombre.
- CONSTRAINT: Sirve para darle un nombre a la regla. Si el insert falla, SQL te chiva exactamente qué regla ha saltado.
*/
```
![alt text](img/ejer29.png)
## Ejercicio 30
Crea la tabla dbo.playlist_canciones, que relaciona cada playlist con sus canciones:
```sql
CREATE TABLE dbo.playlist_canciones (
    playlist_id int NOT NULL,
    cancion_id int NOT NULL,
    orden int NOT NULL,
    fecha_agregada datetime2(0) NOT NULL CONSTRAINT DF_playlist_canciones_fecha DEFAULT SYSDATETIME(),
    
    CONSTRAINT PK_playlist_canciones PRIMARY KEY (playlist_id, cancion_id),
    CONSTRAINT FK_pc_playlists FOREIGN KEY (playlist_id) REFERENCES dbo.playlists (playlist_id) ON DELETE CASCADE,
    CONSTRAINT FK_pc_canciones FOREIGN KEY (cancion_id) REFERENCES dbo.canciones (cancion_id),
    CONSTRAINT CK_playlist_canciones_orden CHECK (orden > 0)
);

/* 
NUEVOS CONCEPTOS PARA EL EXAMEN:

1. PRIMARY KEY (playlist_id, cancion_id) -> CLAVE PRIMARIA COMPUESTA:
   Como aquí no hay un "ID autonumérico" propio, juntamos las dos columnas para crear una clave única. 
   Esto garantiza que no puedas meter exactamente la misma canción dos veces dentro de la misma playlist. 
   Es la fusión de ambos datos lo que no se puede repetir.

2. ON DELETE CASCADE -> BORRADO EN CASCADA:
   Piensa en los menús del McDonald's. Si el jefe decide borrar el "Menú Big Mac" del sistema, las patatas y la bebida asociadas a ese menú específico también deben desaparecer de la oferta. 
   Aquí le decimos a SQL: "Si un usuario elimina su playlist en la tabla original, ven aquí y borra automáticamente todas las filas de canciones que estaban dentro de esa playlist". Evita que queden datos "huérfanos" o basura en la base de datos.

3. CHECK (condición) -> EL PORTERO DE DISCOTECA (RESTRICCIÓN DE VALIDACIÓN):
   Es una regla matemática estricta. Al poner CHECK (orden > 0), le estás diciendo a la base de datos que prohíba la entrada a cualquier dato que no cumpla esa condición. 
   Si intentas insertar que la canción va en la posición 0 o en la posición -5 de la playlist, el "portero" (CHECK) te bloqueará el INSERT y dará error.
*/
```
![alt text](img/ejer30.png)
## Ejercicio 31
Tras una reunión con Producto, hay dos cambios en `playlists`. Aplícalos con `ALTER TABLE`:

- Añadir la columna opcional `descripcion` de tipo `nvarchar(200)`.
- Añadir una restricción que obligue a que el nombre tenga al menos 3 caracteres.
```sql

```
![alt text](img/ejer31.png)

# 7. DML: insertar, actualizar y borrar
## Ejercicio 32
Inserta en una sola instrucción estas tres playlists, sin indicar playlist_id, es_publica ni fecha_creacion. Después consulta la tabla.

Salida esperada (la columna fecha_creacion mostrará la fecha y hora de tu ejecución):

```sql
INSERT INTO dbo.playlists (usuario_id, nombre)
VALUES 
    (1, 'Perreo Mañanero'),
    (2, 'Rock para currar'),
    (3, 'Code & Techno');
/*
VALUES (...), (...): Puedes meter varias filas de golpe separándolas con comas en el mismo INSERT.
Las columnas que no nombramos (es_publica, fecha, id) se rellenan solas gracias al DEFAULT y al IDENTITY que pusimos al crear la tabla.
*/

```
![alt text](img/ejer32.png)
## Ejercicio 33
Añade canciones a las playlists:

- A la playlist 1, las canciones 103, 104 y 113, con un `INSERT` de varias filas.
- A la playlist 2, las canciones 106, 107 y 110, con un `INSERT` de varias filas.
- A la playlist 3, todas las canciones de los géneros `House` y `Techno`, con un `INSERT ... SELECT` que use un JOIN con `generos` (sin escribir los ids de las canciones a mano).

```sql
-- Playlist 1 (Insert múltiple manual)
INSERT INTO dbo.playlist_canciones (playlist_id, cancion_id)
VALUES (1, 103), (1, 104), (1, 113);

-- Playlist 2 (Insert múltiple manual)
INSERT INTO dbo.playlist_canciones (playlist_id, cancion_id)
VALUES (2, 106), (2, 107), (2, 110);

-- Playlist 3 (INSERT ... SELECT)
INSERT INTO dbo.playlist_canciones (playlist_id, cancion_id)
SELECT 3, c.cancion_id
FROM dbo.canciones c
INNER JOIN dbo.generos g ON c.genero_id = g.genero_id
WHERE g.nombre IN ('House', 'Techno');

/*
INSERT ... SELECT: Brutal para evitar escribir a mano. En lugar de poner "VALUES", haces un SELECT normal que busque las canciones de esos géneros, y todo el resultado de ese SELECT se inserta de golpe en la tabla de destino.
*/
```
![alt text](img/ejer33.png)

## Ejercicio 34
Comprueba que las restricciones protegen los datos. Ejecuta cada intento por separado, anota el número de error y qué restricción lo provoca:

1. Añadir otra vez la canción 103 a la playlist 1.
2. Añadir la canción 999 a la playlist 1.
3. Crear una playlist para alexbeats llamada `AB`.
4. Crear otra playlist para alexbeats llamada `Perreo Mañanero`.
```sql
-- Intento 1: Añadir otra vez la canción 103 a la playlist 1
INSERT INTO dbo.playlist_canciones (playlist_id, cancion_id) 
VALUES (1, 103);
/* Error 2627: Violación de la CLAVE PRIMARIA. Como esta pareja de IDs ya existe, impide los duplicados. */

-- Intento 2: Añadir la canción 999 a la playlist 1
INSERT INTO dbo.playlist_canciones (playlist_id, cancion_id) 
VALUES (1, 999);
/* Error 547: Conflicto de CLAVE FORÁNEA. La canción 999 no existe en la tabla principal de canciones. */

-- Intento 3: Crear una playlist para alexbeats (1) llamada AB
INSERT INTO dbo.playlists (usuario_id, nombre) 
VALUES (1, 'AB');
/* Error 547: Conflicto con el CHECK. El nombre tiene solo 2 letras y le pusimos un mínimo de 3. */

-- Intento 4: Crear otra playlist para alexbeats llamada Perreo Mañanero
INSERT INTO dbo.playlists (usuario_id, nombre) 
VALUES (1, 'Perreo Mañanero');
/* Error 2627: Violación de la regla UNIQUE. El usuario 1 ya tiene una lista con ese nombre exacto. */
```
![alt text](img/ejer34.png)
## Ejercicio 35
Aplica dos actualizaciones:

- Añade a la playlist 2 la descripción `Guitarras para la oficina`.
- Con un `UPDATE` que haga JOIN con `usuarios`, haz públicas todas las playlists cuyo dueño tenga plan `Premium`.
```sql
-- Actualización 1: Añadir descripción a la playlist 2
UPDATE dbo.playlists
SET descripcion = 'Guitarras para la oficina'
WHERE playlist_id = 2;

-- Actualización 2: Hacer públicas las listas de los usuarios Premium
UPDATE p
SET p.es_publica = 1
FROM dbo.playlists p
INNER JOIN dbo.usuarios u ON p.usuario_id = u.usuario_id
WHERE u.plan_suscripcion = 'Premium';

/* 
UPDATE con JOIN: Te permite actualizar una tabla (playlists) filtrando por una condición de otra tabla conectada (usuarios). 
En T-SQL, primero pones UPDATE con el alias de la tabla que vas a modificar (p), luego el SET, y después montas el FROM y el JOIN normal.
*/
```
![alt text](img/ejer35.png)
## Ejercicio 36
Obtén un resumen de las playlists: id, dueño, nombre, si es pública y número de canciones. Ordena por id.
```sql
SELECT 
    p.playlist_id,
    u.nombre_usuario,
    p.nombre,
    p.es_publica,
    COUNT(pc.cancion_id) AS num_canciones
FROM dbo.playlists p
INNER JOIN dbo.usuarios u ON p.usuario_id = u.usuario_id
LEFT JOIN dbo.playlist_canciones pc ON p.playlist_id = pc.playlist_id
GROUP BY 
    p.playlist_id,
    u.nombre_usuario,
    p.nombre,
    p.es_publica
ORDER BY 
    p.playlist_id;

/*
COUNT() con GROUP BY: Como pides contar canciones, tienes que agrupar por TODAS las demás columnas que has puesto en el SELECT.
LEFT JOIN en el recuento: Usamos LEFT JOIN para conectar las canciones. Así, si en el futuro alguien crea una playlist sin canciones, saldrá en la tabla con un 0 en vez de desaparecer.
*/
```
![alt text](img/ejer36.png)
## Ejercicio 37
Aplica estos borrados:

1. Quita la canción `Forja` (110) de la playlist 2.
2. Intenta borrar la playlist 3 directamente. Anota el error.
3. Borra la playlist 3 correctamente, en el orden necesario.
(paso por paso este ejreciico que si no da error)
```sql
-- Paso 1: Quitar la canción Forja (110) de la playlist 2
DELETE FROM dbo.playlist_canciones
WHERE playlist_id = 2 AND cancion_id = 110;

-- Paso 2: Intentar borrar la playlist 3 directamente (¡Dará error!)
DELETE FROM dbo.playlists
WHERE playlist_id = 3;

/* 
CHULETA: Error 547 (Conflicto de REFERENCE). 
Como no le pusimos borrado en cascada al crear la tabla, SQL frena el borrado porque la playlist aún tiene canciones asociadas en la tabla intermedia. 
*/

-- Paso 3: Borrar la playlist 3 correctamente (orden lógico)

-- 3.1 Primero vaciamos la caja (borramos sus canciones)
DELETE FROM dbo.playlist_canciones
WHERE playlist_id = 3;

-- 3.2 Luego ya podemos destruir la caja (borrar la playlist)
DELETE FROM dbo.playlists
WHERE playlist_id = 3;
```
![alt text](img/ejer37.png)
## Ejercicio 38
Soporte quiere probar qué pasaría si marta_rock (usuario 2) pasara a Premium, sin que el cambio quede guardado. Dentro de una transacción explícita, actualiza su plan, consulta el valor, deshaz el cambio y vuelve a consultarlo.
```sql
-- 1. Abrimos la sala de simulación
BEGIN TRAN;

-- 2. Hacemos el cambio
UPDATE dbo.usuarios
SET plan_suscripcion = 'Premium'
WHERE usuario_id = 2;

-- 3. Consultamos para ver que el cambio se ha aplicado temporalmente
SELECT 
    'Dentro de la transacción, tras el UPDATE' AS Momento, 
    plan_suscripcion 
FROM dbo.usuarios 
WHERE usuario_id = 2;

-- 4. Botón de deshacer (cancelamos todos los cambios hechos desde el BEGIN TRAN)
ROLLBACK TRAN;

-- 5. Consultamos de nuevo para confirmar que ha vuelto a ser Free
SELECT 
    'Después del ROLLBACK' AS Momento, 
    plan_suscripcion 
FROM dbo.usuarios 
WHERE usuario_id = 2;

/*
- BEGIN TRAN: Inicia una transacción. A partir de aquí, ningún cambio es definitivo hasta que tú lo digas.
- ROLLBACK TRAN: Cancela todos los cambios realizados desde el BEGIN TRAN (Deshacer).
- COMMIT TRAN (no se usa aquí, pero para el examen): Es el botón de "Guardar". Si haces COMMIT en vez de ROLLBACK, los cambios se vuelven permanentes.
*/
```
![alt text](img/ejer38.png)
## Ejercicio 39
Deja SonoraDB como estaba: elimina las tablas playlist_canciones y playlists en el orden correcto y de forma que el script no falle si ya no existen. Comprueba con sys.tables que vuelven a quedar las 8 tablas del Ejercicio 2.
```sql
DROP TABLE IF EXISTS dbo.playlist_canciones;

DROP TABLE IF EXISTS dbo.playlists;

SELECT name AS nombre_tabla 
FROM sys.tables
ORDER BY name;

```
![alt text](img/ejer39.png)