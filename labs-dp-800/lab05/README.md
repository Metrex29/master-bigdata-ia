# Laboratorio 05: seguridad de datos en Azure SQL

Práctica de configuración y validación de controles de seguridad en Azure SQL.
Se trabajan el enmascaramiento dinámico de datos y la seguridad a nivel de fila
utilizando una base de datos de ejemplo.

## Objetivos

- Crear y conectar una base de datos Azure SQL.
- Preparar tablas y datos ficticios para las pruebas.
- Ocultar información sensible con Dynamic Data Masking.
- Verificar el comportamiento de usuarios sin permiso `UNMASK`.
- Restringir filas mediante Row-Level Security.
- Comprobar el resultado con usuarios de regiones diferentes.
- Eliminar los recursos de Azure al finalizar.

## Contenido

- [`lab05.md`](lab05.md): guía completa, con explicaciones, ejemplos SQL y
	capturas de cada paso.
- [`img/`](img/): capturas organizadas y renombradas por orden de realización.

## Requisitos

- Suscripción de Azure con permisos para crear recursos SQL.
- Visual Studio Code.
- Extensión de SQL Server para Visual Studio Code.
- Una base de datos Azure SQL para las pruebas.
- Permisos suficientes para crear usuarios, funciones y políticas de seguridad.

## Flujo de trabajo

1. Provisiona la base de datos y configura el acceso de red.
2. Conecta Azure SQL desde Visual Studio Code.
3. Crea la tabla de clientes y carga datos ficticios.
4. Aplica una máscara a la información sensible.
5. Consulta la tabla con un usuario sin `UNMASK` y verifica el resultado.
6. Crea la función de predicado y la política de Row-Level Security.
7. Consulta los datos con usuarios de regiones distintas.
8. Elimina la base de datos y los recursos de Azure cuando termines.

## Controles de seguridad

### Dynamic Data Masking

La máscara dinámica modifica la presentación de un valor para los usuarios que
no tienen permiso para ver el dato original. No sustituye al cifrado ni cambia
el valor almacenado en la tabla.

### Row-Level Security

RLS aplica un predicado automáticamente a las consultas para que cada usuario
solo pueda ver las filas autorizadas. La función y la política deben probarse
con varias identidades para detectar configuraciones demasiado permisivas.

## Buenas prácticas

- Utiliza datos ficticios durante el laboratorio.
- No guardes contraseñas, claves ni cadenas de conexión en el repositorio.
- Concede `UNMASK` únicamente a los usuarios que lo necesiten.
- Limita las reglas de firewall a las direcciones IP necesarias.
- Revisa también las reglas de escritura cuando configures RLS.
- Elimina los recursos de prueba para evitar costes inesperados.

Consulta [`lab05.md`](lab05.md) para seguir el procedimiento completo.
