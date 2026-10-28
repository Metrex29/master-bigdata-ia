# Implement CI/CD with SQL Database Projects
# Configure your development environment
Comprobamos que tenemos todo instalado.
![alt text](img/image.png)
Autorizamos el acceso a GitHub CLI.
![alt text](img/image-1.png)
Instalamos la plantilla que se nos solicita.
![alt text](img/image-2.png)
# Create a SQL database project

Creamos la carpeta para el proyecto.
![alt text](img/image-3.png)
Inicializamos el proyecto.
![alt text](img/image-4.png)
Creamos las tablas.
![alt text](img/image-5.png)
En la base de datos, creamos la siguiente tabla.
![alt text](img/image-6.png)
Creamos los procedimientos almacenados.
![alt text](img/image-7.png)
Y ponemos lo siguiente dentro de ellos.
![alt text](img/image-8.png)
# Build the project locally
Ejecutamos el siguiente comando.
![alt text](img/image-9.png)
# Initialize Git and create a GitHub repository
Inicializamos Git y ponemos esto dentro de `.gitignore`.
![alt text](img/image-10.png)
Creamos el repositorio privado.
![alt text](img/image-11.png)
# Configure the GitHub secrets for deployment
Nos conectamos con nuestra contraseña y el enlace de ADO.NET.
# Create the GitHub Actions workflow
Creamos la siguiente carpeta.
![alt text](img/image-12.png)
Y ponemos lo siguiente en el flujo de trabajo.
![alt text](img/image-13.png)
# Push and verify the first deployment
Hacemos push.
![alt text](img/image-14.png)
Accedemos al navegador para comprobar si se ha subido todo correctamente,
como vemos aquí.
![alt text](img/image-15.png)
Aquí podemos ver que solo ha fallado por problemas con los triggers.
![alt text](img/image-16.png)
Ejecutamos la siguiente consulta en Azure Portal para comprobar que todo está bien con Query Editor.
![alt text](img/image-17.png)
# Push a schema change
Añadimos esta nueva tabla al inventario.
![alt text](img/image-18.png)
Hacemos commit y ejecutamos.
![alt text](img/image-19.png)
![alt text](img/image-20.png)
# Cleanup
Habríamos finalizado con este comando.
![alt text](img/image-21.png)