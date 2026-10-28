# Crear una base de datos Azure SQL

Creamos la base de datos con la configuración necesaria.

![Creación de la base de datos](img/01-crear-base-datos.png)

En la configuración de red habilitamos el acceso público necesario para la
práctica y añadimos nuestra dirección IP al firewall.

![Configuración de red](img/02-configurar-red.png)

Revisamos la configuración y creamos el recurso.

![Revisión y creación](img/03-revisar-y-crear.png)

# Crear tablas de ejemplo

Conectamos la base de datos desde Visual Studio Code.

![Conexión desde Visual Studio Code](img/04-conectar-desde-vscode.png)

Creamos y ejecutamos la consulta para generar las tablas de ejemplo.

![Creación de las tablas](img/05-crear-tablas.png)

# Implementar Dynamic Data Masking

Insertamos datos de prueba y configuramos el enmascaramiento de las columnas
que contienen información sensible.

![Configuración del enmascaramiento](img/06-configurar-enmascaramiento.png)

![Inserción de datos de prueba](img/07-insertar-datos.png)

Creamos un usuario de prueba sin el permiso `UNMASK` y comprobamos que los datos
se muestran enmascarados.

![Prueba sin permiso UNMASK](img/08-probar-sin-unmask.png)

# Implementar Row-Level Security

Preparamos la seguridad a nivel de fila para filtrar los registros según la
región del usuario.

![Preparación de la seguridad por filas](img/09-preparar-seguridad-filas.png)

Creamos el esquema de seguridad y la función de predicado que filtra las filas
según la región del usuario.

![Creación de la función de predicado](img/10-crear-funcion-predicado.png)

Creamos una política de seguridad que aplica la función a la tabla
`Customers`.

![Creación de la política de seguridad](img/11-crear-politica-seguridad.png)

Probamos Row-Level Security realizando consultas con usuarios de regiones
diferentes.

![Prueba de seguridad por filas](img/12-probar-seguridad-filas.png)

# Limpieza

Al terminar, eliminamos la base de datos y los recursos creados en Azure para
evitar costes innecesarios.

![Eliminación de los recursos](img/13-eliminar-recursos.png)