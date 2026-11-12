# 📋Clase 20 - Herencia y Polimorfismo

# Sesión 1: Herencia

## 📌 Definición de Herencia

> Es un mecanismo que permite crear nuevas clases como una extensión de otras clases ya definidas. La clase que se extiende (hija) hereda los métodos y atributos de la clase extendida (Padre), pudiendo sobrescribirlos y cambiar así su comportamiento.

> Para indicar que una clase hereda de otra se usa el mismo nombre de la clase de la que se hereda entre paréntesis después del nombre de la nueva clase.

---

```python
class Mamifero:
    def __init__(self, sangre):
        self.sangre = sangre
    def tipo_sangre(self):
        print(self.sangre)

class Elefante(Mamifero):
    def tipo_sangre(self):
        print('El tipo de sangre es', self.sangre)
j = Elefante('Frío')
j.tipo_sangre()
```

**Salida esperada:**

```plain text
El tipo de sangre es Frío
```

---

# 📌 Sobrescribir métodos y añadir atributos

> Si se quiere especificar un nuevo atributo cuando se crea un objeto Elefante bastaría con escribir un nuevo método `__init__` para la clase que se ejecutaría en lugar del `__init__` heredado.

---

```python
class Mamifero:
    def __init__(self, sangre):
        self.sangre = sangre
    def tipo_sangre(self):
        print(self.sangre)
class Elefante(Mamifero):
    def __init__(self, sangre, sexo):
        self.sangre = sangre
        self.sexo = sexo
    def tipo_sangre(self):
        print('El tipo de sangre es', self.sangre)
j = Elefante('Frío', 'hembra')
j.sexo  # 'hembra'
```
**Salida esperada:**

```plain text
'hembra'
```
---

# 📌 Ejemplo sin herencia

> La herencia es la capacidad que tiene una clase de heredar los atributos y métodos de otra, algo que nos permite reutilizar código y hacer programas óptimos.

> **Ejemplo sin herencia:** Supongamos que nos piden diseñar una estructura para una tienda que vendía tres tipos de productos: adornos, alimentos y libros. Si partimos de una clase que contenga todos los atributos, quedaría más o menos así:

---

```python
class Producto:
    def __init__(self, referencia, tipo, nombre,
                 pvp, descripcion, productor=None,
                 distribuidor=None, isbn=None, autor=None):
        self.referencia = referencia
        self.tipo = tipo
        self.nombre = nombre
        self.pvp = pvp
        self.descripcion = descripcion
        self.productor = productor
        self.distribuidor = distribuidor
        self.isbn = isbn
        self.autor = autor
adorno = Producto('000A', 'ADORNO', 'Vaso Adornado', 15,
                  'Vaso de porcelana con dibujos')
print(adorno)
print(adorno.tipo)
print(vars(adorno))
```

---

**Salida esperada:**

```plain text
<__main__.Producto object at 0x7f7d2f34b610>
ADORNO
{'referencia': '000A', 'tipo': 'ADORNO', 'nombre': 'Vaso Adornado', 'pvp': 15, 'descripcion': 'Vaso de porcelana con dibujos', 'productor': None, 'distribuidor': None, 'isbn': None, 'autor': None}
```

---

# 📌 Superclases

> La idea de la herencia es identificar una clase base (la superclase o clase Padre) con los atributos comunes y luego crear las demás clases heredando de ella (las subclases o clases hijas) extendiendo sus campos específicos. En nuestro caso esa clase Padre o Superclase sería el Producto en sí mismo:

---

```python
class Producto:
    def __init__(self, referencia, nombre, pvp, descripcion):
        self.referencia = referencia
        self.nombre = nombre
        self.pvp = pvp
        self.descripcion = descripcion

    def __str__(self):
        return f"REFERENCIA\t {self.referencia}\n" \
               f"NOMBRE\t\t {self.nombre}\n" \
               f"PVP\t\t {self.pvp}\n" \
               f"DESCRIPCIÓN\t {self.descripcion}\n"
```

---

# 📌 Subclases

> Para heredar los atributos y métodos de una clase en otra sólo tenemos que pasarla entre paréntesis durante la definición:

---

```python
class Adorno(Producto):
    pass

adorno = Adorno(2034, "Vaso adornado", 15, "Vaso de porcelana")
print(adorno)
```

**Salida esperada:**

```plain text
REFERENCIA    2034
NOMBRE        Vaso adornado
PVP           15
DESCRIPCIÓN   Vaso de porcelana
```

---

> Como se puede apreciar es posible utilizar el comportamiento de una superclase sin definir nada en la subclase.

# 📌 Subclases con atributos adicionales

---

```python
class Alimento(Producto):
    productor = ""
    distribuidor = ""

    def __str__(self):
        return f"REFERENCIA\t {self.referencia}\n" \
               f"NOMBRE\t\t {self.nombre}\n" \
               f"PVP\t\t {self.pvp}\n" \
               f"DESCRIPCIÓN\t {self.descripcion}\n" \
               f"PRODUCTOR\t {self.productor}\n" \
               f"DISTRIBUIDOR\t {self.distribuidor}\n"

class Libro(Producto):
    isbn = ""
    autor = ""

    def __str__(self):
        return f"REFERENCIA\t {self.referencia}\n" \
               f"NOMBRE\t\t {self.nombre}\n" \
               f"PVP\t\t {self.pvp}\n" \
               f"DESCRIPCIÓN\t {self.descripcion}\n" \
               f"ISBN\t\t {self.isbn}\n" \
               f"AUTOR\t\t {self.autor}\n"
```

---

# 📌 Usar las subclases

> Para utilizarlas simplemente tendríamos que establecer los atributos después de crear los objetos:

---

```python
alimento = Alimento(2035, "Botella de Aceite de Oliva", 5, "250 ML")
alimento.productor = "La Aceitera"
alimento.distribuidor = "Distribuciones SA"
print(alimento)

libro = Libro(2036, "Cocina Mediterránea", 9, "Recetas sanas y buenas")
libro.isbn = "0-123456-78-9"
libro.autor = "Doña Juana"
print(libro)
```

**Salida esperada:**

```plain text
REFERENCIA    2035
NOMBRE        Botella de Aceite de Oliva
PVP           5
DESCRIPCIÓN   250 ML
PRODUCTOR     La Aceitera
DISTRIBUIDOR  Distribuciones SA

REFERENCIA    2036
NOMBRE        Cocina Mediterránea
PVP           9
DESCRIPCIÓN   Recetas sanas y buenas
ISBN          0-123456-78-9
AUTOR         Doña Juana
```

---

> Ejercicio 1 . Tomando como referencia el ejemplo anterior crear una Superclase llamada Vehículo con sus respectivos atributos comunes. Luego crear al menos tres subclases (con sus atributos adicionales) del tipo: Coche, Moto, Camión, Autobús. Crear por lo menos un objeto de cada subclase y muestra en pantalla los resultados.

---

# Trabajando en conjunto

> Gracias a la flexibilidad de Python podemos manejar objetos de distintas clases masivamente de una forma muy simple. Vamos a empezar creando una lista con nuestros tres productos de subclases distintas:

---

```python
productos = [adorno, alimento]
productos.append(libro)

print(productos)
```

Salida:

```python
[<__main__.Adorno object at 0x0000027EB304D150>, <__main__.Alimento object at 0x0000027EB3071F10>, <__main__.Libro object at 0x0000027EB3022150>]
```

---

Ahora si queremos recorrer todos los productos de la lista podemos usar un bucle `for`.

```python
for producto in productos:
    print(producto, "\n")
```

Salida:

```plain text
REFERENCIA      2034
NOMBRE          Vaso adornado
PVP             15
DESCRIPCIÓN     Vaso de porcelana

REFERENCIA      2035
NOMBRE          Botella de Aceite de Oliva
PVP             5
DESCRIPCIÓN     250 ML
PRODUCTOR       La Aceitera
DISTRIBUIDOR    Distribuciones SA

REFERENCIA      2036
NOMBRE          Cocina Mediterránea
PVP             9
DESCRIPCIÓN     Recetas sanas y buenas
ISBN            0-123456-78-9
AUTOR           Doña Juana
```

---

> También podemos acceder a los atributos, siempre que sean compartidos entre todos los objetos:

```python
for producto in productos:
    print(producto.referencia, producto.nombre)
```
Salida:

```plain text
2034 Vaso adornado
2035 Botella de Aceite de Oliva
2036 Cocina Mediterránea
```
---

> Si un objeto no tiene el atributo al que queremos acceder nos dará error:

```python
for producto in productos:
    print(producto.autor)
```
Salida:

```plain text
AttributeError
Cell In[7], line 2
----> 2     print(producto.autor)

AttributeError: 'Adorno' object has no attribute 'autor'
```
---

Por suerte podemos hacer una comprobación con la función `isinstance()` para determinar si una instancia es de una determinada clase y así mostrar unos atributos u otros:

```python
for producto in productos:
    if isinstance(producto, Adorno):
        print(producto.referencia, producto.nombre)
    elif isinstance(producto, Alimento):
        print(producto.referencia, producto.nombre, producto.productor)
    elif isinstance(producto, Libro):
        print(producto.referencia, producto.nombre, producto.isbn)
```

Salida:

```plain text
2034 Vaso adornado
2035 Botella de Aceite de Oliva La Aceitera
2036 Cocina Mediterránea 0-123456-78-9
```

# Ejercicios propuestos:

## Ejercicio P1. Sistema de gestión de empleados

### Enunciado

> Una empresa tecnológica necesita desarrollar un programa para gestionar la información de sus empleados. Actualmente cuenta con tres tipos de trabajadores: desarrolladores, analistas de datos y administradores de sistemas.

Debes desarrollar una estructura de clases basada en herencia que permita representar a los distintos trabajadores sin repetir atributos ni métodos comunes.

### Requisitos

1. Crear una superclase `Empleado` con los atributos `id_empleado`, `nombre`, `salario_base` y `departamento`.
2. Implementar un método `mostrar_informacion()` que muestre los datos del empleado.
3. Crear tres subclases:
- `Desarrollador`: añadir los atributos `lenguaje_principal` y `nivel`.
- `AnalistaDatos`: añadir los atributos `herramienta_bi` y `especialidad`.
- `AdministradorSistemas`: añadir los atributos `sistema_operativo` y `certificacion`.
4. Sobrescribir `mostrar_informacion()` en las tres subclases para incluir sus atributos específicos.
5. Crear al menos dos objetos de cada subclase.
6. Almacenar los seis objetos en una única lista llamada `empleados`.
7. Recorrer la lista e imprimir la información de todos los empleados.
### Salida esperada (orientativa)

```plain text
ID: E001
Nombre: Ana López
Departamento: Desarrollo
Salario base: 2800 €
Lenguaje principal: Python
Nivel: Senior

ID: E002
Nombre: Carlos Pérez
Departamento: Datos
Salario base: 2600 €
Herramienta BI: Power BI
Especialidad: Análisis de ventas

ID: E003
Nombre: Laura Gómez
Departamento: Infraestructura
Salario base: 2900 €
Sistema operativo: Linux
Certificación: AZ-104
```

La salida anterior representa únicamente tres empleados de ejemplo. Tu programa debe mostrar los seis.

---

## Ejercicio P2. Refactorización de un sistema de dispositivos IoT

### Enunciado

> Una empresa especializada en soluciones de *Smart Agriculture* ha desarrollado un programa para gestionar los dispositivos IoT instalados en diferentes explotaciones agrícolas.
El programa funciona, pero presenta un problema de diseño: **todos los tipos de sensores se representan mediante una única clase**, que contiene atributos que no corresponden a todos los dispositivos.

Tu tarea consiste en **refactorizar el código utilizando herencia**, creando una superclase y cuatro clases hijas.

### Código original que debes refactorizar

```python
class DispositivoIoT:
    def __init__(
        self,
        device_id,
        nombre,
        ubicacion,
        tipo,
        valor,
        unidad,
        profundidad=None,
        calibracion=None,
        altitud=None,
        precision=None,
        orientacion=None,
        velocidad_maxima=None,
        capacidad=None,
        nivel_bateria=None
    ):
        self.device_id = device_id
        self.nombre = nombre
        self.ubicacion = ubicacion
        self.tipo = tipo
        self.valor = valor
        self.unidad = unidad

        self.profundidad = profundidad
        self.calibracion = calibracion
        self.altitud = altitud
        self.precision = precision
        self.orientacion = orientacion
        self.velocidad_maxima = velocidad_maxima
        self.capacidad = capacidad
        self.nivel_bateria = nivel_bateria

    def mostrar_informacion(self):
        print("ID:", self.device_id)
        print("Nombre:", self.nombre)
        print("Ubicación:", self.ubicacion)
        print("Tipo:", self.tipo)
        print("Valor:", self.valor, self.unidad)

        if self.tipo == "HUMEDAD":
            print("Profundidad:", self.profundidad)
            print("Calibración:", self.calibracion)

        elif self.tipo == "TEMPERATURA":
            print("Altitud:", self.altitud)
            print("Precisión:", self.precision)

        elif self.tipo == "VIENTO":
            print("Orientación:", self.orientacion)
            print("Velocidad máxima:", self.velocidad_maxima)

        elif self.tipo == "TANQUE":
            print("Capacidad:", self.capacidad)
            print("Nivel de batería:", self.nivel_bateria)


sensor1 = DispositivoIoT(
    "DEV001", "Sensor de suelo", "Parcela A",
    "HUMEDAD", 45, "%",
    profundidad=30, calibracion="Automática"
)

sensor2 = DispositivoIoT(
    "DEV002", "Sensor ambiental", "Parcela B",
    "TEMPERATURA", 26, "°C",
    altitud=650, precision=0.5
)

sensor3 = DispositivoIoT(
    "DEV003", "Anemómetro", "Parcela C",
    "VIENTO", 18, "km/h",
    orientacion="Norte", velocidad_maxima=80
)

sensor4 = DispositivoIoT(
    "DEV004", "Tanque principal", "Parcela A",
    "TANQUE", 75, "%",
    capacidad=5000, nivel_bateria=90
)

dispositivos = [sensor1, sensor2, sensor3, sensor4]

for dispositivo in dispositivos:
    dispositivo.mostrar_informacion()
    print("-" * 40)
```

### Requisitos de refactorización

Debes transformar el programa original en una estructura de cinco clases:

![Imagen](images/clase-20-herencia-y-polimorfismo/image-001.png)

La clase `DispositivoIoT` debe contener únicamente los atributos compartidos por todos los dispositivos: `device_id`, `nombre`, `ubicacion`, `valor` y `unidad`.

También debe implementar el método `mostrar_informacion()`.

Cada subclase debe añadir exclusivamente los atributos que necesita:

| Subclase | Atributos adicionales |
| --- | --- |
| `SensorHumedad` | `profundidad`, `calibracion` |
| `SensorTemperatura` | `altitud`, `precision` |
| `SensorViento` | `orientacion`, `velocidad_maxima` |
| `SensorTanque` | `capacidad`, `nivel_bateria` |

Cada subclase debe sobrescribir el método `mostrar_informacion()` para mostrar los atributos comunes y los específicos de su dispositivo.

8. Crear al menos dos objetos de cada subclase, obteniendo un total de ocho dispositivos.
9. Almacenar todos los objetos en una única lista llamada `dispositivos`.
10. Recorrer la lista y ejecutar `mostrar_informacion()` para cada dispositivo.
11. Utilizar `isinstance()` para identificar el tipo de dispositivo y mostrar un mensaje personalizado.
12. Comprobar que los objetos no contienen atributos innecesarios utilizando `vars()`.
### Salida esperada (orientativa)

```plain text
ID: DEV001
Nombre: Sensor de suelo
Ubicación: Parcela A
Valor: 45 %
Profundidad: 30 cm
Calibración: Automática
Categoría: Sensor de humedad
----------------------------------------

ID: DEV002
Nombre: Sensor ambiental
Ubicación: Parcela B
Valor: 26 °C
Altitud: 650 m
Precisión: 0.5 °C
Categoría: Sensor de temperatura
----------------------------------------
```

**Resultado esperado:** El nuevo programa debe conservar la funcionalidad original, eliminar los atributos innecesarios y aprovechar la herencia para reducir la duplicación de código.

---

## Ejercicio P3. Gestión de recursos de un laboratorio de Big Data

### Enunciado

> Un centro de formación tecnológica necesita desarrollar una aplicación para gestionar los recursos informáticos utilizados en sus laboratorios de Big Data e Inteligencia Artificial.
El laboratorio dispone de ordenadores, servidores y dispositivos de procesamiento Edge AI.

Debes implementar un sistema basado en herencia para organizar estos recursos, consultar su información y calcular su consumo eléctrico.

### Requisitos

Desarrollar una clase `RecursoComputacional` con los siguientes atributos:

- `id_recurso`: identificador único.
- `nombre`: nombre del equipo.
- `fabricante`: fabricante del dispositivo.
- `potencia_w`: potencia eléctrica en vatios.
- `horas_uso`: horas acumuladas de funcionamiento.
La superclase debe incluir estos métodos:

- `mostrar_informacion()`: muestra los atributos comunes.
- `calcular_consumo()`: devuelve el consumo eléctrico acumulado en kWh, calculado como `(potencia_w * horas_uso) / 1000`.
| Subclase | Atributos específicos |
| --- | --- |
| `Ordenador` | `procesador`, `ram_gb`, `sistema_operativo` |
| `Servidor` | `num_cpu`, `ram_gb`, `almacenamiento_tb` |
| `DispositivoEdge` | `modelo_gpu`, `memoria_gpu_gb`, `tipo_inferencia` |

Cada subclase debe sobrescribir el método `mostrar_informacion()` para mostrar sus atributos específicos.

13. Crear al menos dos objetos de cada subclase.
14. Guardar todos los objetos en una lista `recursos`.
15. Recorrer la lista para mostrar la información de cada recurso.
16. Calcular el consumo eléctrico individual de cada dispositivo.
17. Calcular el consumo total acumulado de todos los recursos.
18. Utilizar `isinstance()` para contar cuántos objetos hay de cada subclase.
19. Identificar qué dispositivo tiene el mayor consumo eléctrico.
### Salida esperada (orientativa)

```plain text
========== LABORATORIO BIG DATA ==========

Recurso: PC-01
Tipo: Ordenador
Fabricante: Dell
Procesador: Intel Core i7
RAM: 32 GB
Sistema operativo: Windows 11
Consumo acumulado: 12.5 kWh

Recurso: SRV-01
Tipo: Servidor
Fabricante: HPE
Número de CPU: 2
RAM: 128 GB
Almacenamiento: 4 TB
Consumo acumulado: 42.0 kWh

========== RESUMEN DEL LABORATORIO ==========

Ordenadores: 2
Servidores: 2
Dispositivos Edge: 2

Consumo total: 78.5 kWh
Dispositivo de mayor consumo: SRV-01
```

> Los valores anteriores son orientativos y deben corresponder a los datos de los objetos que crees.

---

# Sesión 2: Polimorfismo

# Polimorfismo.

> 💡 El polimorfismo es una propiedad de la herencia por la que objetos de distintas subclases pueden responder a una misma acción. La polimorfia es implícita en Python, ya que todas las clases son subclases de una superclase común llamada `Object`. Por ejemplo, la siguiente función aplica una rebaja al precio de un producto:

---

## Ejemplo: Sistema de notificaciones

### Enunciado

> 💡 Una empresa necesita enviar notificaciones a sus usuarios mediante tres canales: **correo electrónico, SMS y WhatsApp**.
Vamos a resolver el mismo problema de dos formas:

1. **Sin polimorfismo:** el programa comprueba qué tipo de notificación recibe y decide qué método ejecutar.
2. **Con polimorfismo:** todas las clases ofrecen el mismo método `enviar()`, pero cada una lo implementa de manera diferente.
> En ambos casos utilizaremos **herencia simple**. No utilizaremos `super()` ni herencia múltiple.

---

## Solución 1. Sin polimorfismo

> 💡 La clase padre almacena el destinatario. Cada clase hija tiene un método **con un nombre diferente** para enviar su notificación.

---

```python
class Notificacion:
    def __init__(self, destinatario):
        self.destinatario = destinatario


class Email(Notificacion):
    def enviar_email(self):
        print(f"Enviando EMAIL a{self.destinatario}")


class SMS(Notificacion):
    def enviar_sms(self):
        print(f"Enviando SMS a{self.destinatario}")


class WhatsApp(Notificacion):
    def enviar_whatsapp(self):
        print(f"Enviando WhatsApp a{self.destinatario}")


# Objetos de diferentes clases
notificaciones = [
    Email("alumno@correo.com"),
    SMS("600123456"),
    WhatsApp("600987654")
]


# Hay que identificar el tipo de objeto antes de actuar
for notificacion in notificaciones:
    if isinstance(notificacion, Email):
        notificacion.enviar_email()
    elif isinstance(notificacion, SMS):
        notificacion.enviar_sms()
    elif isinstance(notificacion, WhatsApp):
        notificacion.enviar_whatsapp()
```

---

**Salida esperada:**

```plain text
Enviando EMAIL a alumno@correo.com
Enviando SMS a 600123456
Enviando WhatsApp a 600987654
```

---

> 💡
### ¿Cuál es el problema?

El código que procesa las notificaciones **necesita conocer todas las clases** para saber qué método llamar.

Si mañana añadimos una clase `Telegram`, también tendremos que modificar el bloque `if / elif` para contemplarla.

---

## Solución 2. Con polimorfismo

> 💡 Ahora definimos un método común, `enviar()`, en la clase padre. Las clases hijas **sobrescriben ese método** con su propio comportamiento.

---

```python
class Notificacion:
    def __init__(self, destinatario):
        self.destinatario = destinatario

    def enviar(self):
        print("Enviando notificación genérica")


class Email(Notificacion):
    def enviar(self):
        print(f"Enviando EMAIL a{self.destinatario}")


class SMS(Notificacion):
    def enviar(self):
        print(f"Enviando SMS a{self.destinatario}")


class WhatsApp(Notificacion):
    def enviar(self):
        print(f"Enviando WhatsApp a{self.destinatario}")


# Objetos de diferentes clases
notificaciones = [
    Email("alumno@correo.com"),
    SMS("600123456"),
    WhatsApp("600987654")
]


# Una misma llamada sirve para todos los objetos
for notificacion in notificaciones:
    notificacion.enviar()
```

---

**Salida esperada:**

```plain text
Enviando EMAIL a alumno@correo.com
Enviando SMS a 600123456
Enviando WhatsApp a 600987654
```

---

### ¿Dónde está el polimorfismo?

> 💡 Observa esta instrucción:
```python
notificacion.enviar()
```

Se escribe **exactamente igual** para los tres objetos, pero Python ejecuta un método diferente dependiendo de la clase real del objeto:

- `Email` → `Email.enviar()`.
- `SMS` → `SMS.enviar()`.
- `WhatsApp` → `WhatsApp.enviar()`.
**Misma acción, diferentes comportamientos.** No necesitamos preguntar qué tipo de notificación tenemos.

---

### Ampliación: añadir otro canal

Podemos incorporar una nueva clase sin cambiar el bucle que procesa las notificaciones:

```python
class Telegram(Notificacion):
    def enviar(self):
        print(f"Enviando TELEGRAM a{self.destinatario}")


notificaciones.append(Telegram("@alumno"))

for notificacion in notificaciones:
    notificacion.enviar()
```

El bucle sigue siendo el mismo: cada objeto responde a `enviar()` a su manera.

---

## Conceptos de repaso

> 💡
- **Herencia:** permite crear clases hijas a partir de una clase padre.
- **Sobrescritura:** permite que una clase hija redefina un método heredado.
- **Polimorfismo:** permite utilizar una misma operación (`enviar()`) con objetos de diferentes clases, obteniendo comportamientos distintos.

> Con polimorfismo, el código que utiliza los objetos no necesita decidir cómo trabaja cada clase. Simplemente solicita la acción común y cada objeto responde con su propia implementación.

> 💡 **Nota:** Python también admite polimorfismo sin herencia mediante *duck typing*. Aquí nos centramos en la herencia simple y la sobrescritura de métodos.

> 📖 Ejercicio 2. Crea 2 ejemplos de polimorfismo mediante ***duck typing***** .**

---

### Mas ejemplos:

```python
class Empleado:
    def trabajar(self):
        print("El empleado trabaja en la oficina.")

class Programador(Empleado):
    def trabajar(self):
        print("El programador escribe código.")

class Diseñador(Empleado):
    def trabajar(self):
        print("El diseñador crea prototipos.")

# Lista de empleados de distintos tipos
empleados = [Programador(), Diseñador(), Empleado()]

for e in empleados:
    e.trabajar()

```
Salida

```python
El programador escribe código.
El diseñador crea prototipos.
El empleado trabaja en la oficina.
```
---

### 2 Con la librería `math`

```python
import math

class Figura:
    def area(self):
        pass  # método general, no hace nada

class Cuadrado(Figura):
    def __init__(self, lado):
        self.lado = lado
    
    def area(self):
        return self.lado ** 2

class Circulo(Figura):
    def __init__(self, radio):
        self.radio = radio
    
    def area(self):
        return math.pi * (self.radio ** 2)

# Lista de figuras
figuras = [Cuadrado(4), Circulo(3)]

for f in figuras:
    print(f"Área: {f.area():.2f}")

```
Salida:

```python
Área: 16.00
Área: 28.27
```
---

### 3 Polimorfismo con una función externa

```python
class Guitarra:
    def tocar(self):
        return "Tocando un solo de guitarra."

class Bateria:
    def tocar(self):
        return "Tocando un ritmo de batería."

class Piano:
    def tocar(self):
        return "Tocando una melodía suave."

def concierto(instrumento):
    print(instrumento.tocar())

instrumentos = [Guitarra(), Bateria(), Piano()]

for i in instrumentos:
    concierto(i)

```
Salida:

```python
Tocando un solo de guitarra.
Tocando un ritmo de batería.
Tocando una melodía suave.
```
---

# Ejercicio propuesto

## Ejercicio P4: Polimorfismo en un sistema de procesamiento de datos

> 📖
## 📌 Enunciado

Una empresa de Ingeniería de Datos necesita desarrollar una aplicación que permita procesar archivos procedentes de diferentes fuentes.

Actualmente, la empresa trabaja con tres formatos de archivos: **CSV, JSON y TXT**.

Cada tipo de archivo requiere un procesamiento diferente, pero todos deben permitir ejecutar una misma acción: `procesar()`.

Debes desarrollar una solución utilizando **programación orientada a objetos, herencia simple y polimorfismo**, sin utilizar `super()` ni herencia múltiple.

## Parte A. Crear la superclase

Crea una clase llamada `ArchivoDatos` que contenga los siguientes atributos:

| Atributo | Descripción |
| --- | --- |
| `nombre` | Nombre del archivo. |
| `tamano` | Tamaño del archivo en MB. |

La clase debe implementar estos métodos:

- `mostrar_informacion()`: muestra el nombre y el tamaño del archivo.
- `procesar()`: muestra el mensaje `"Procesamiento genérico de archivo"`.
## Parte B. Crear las subclases

Crea tres clases hijas que hereden de `ArchivoDatos`.

Cada clase debe sobrescribir el método `procesar()` para mostrar un comportamiento diferente.

| Subclase | Comportamiento de `procesar()` |
| --- | --- |
| `ArchivoCSV` | Lee registros separados por comas y los transforma en filas. |
| `ArchivoJSON` | Interpreta objetos JSON y extrae sus propiedades. |
| `ArchivoTXT` | Lee las líneas de texto y realiza una limpieza básica. |

Cada clase hija debe utilizar los atributos heredados `nombre` y `tamano`.

## Parte C. Crear los objetos

Crea los siguientes objetos:

```python
archivo1 = ArchivoCSV("ventas.csv", 15)
archivo2 = ArchivoJSON("sensores.json", 8)
archivo3 = ArchivoTXT("logs.txt", 25)
```

## Parte D. Aplicar polimorfismo

Crea una función llamada `ejecutar_procesamiento()` que reciba un objeto de cualquiera de las tres subclases.

La función debe ejecutar los métodos:

```python
archivo.mostrar_informacion()
archivo.procesar()
```

**Importante:** La función no debe utilizar `if`, `elif`, `isinstance()` ni `type()` para determinar qué clase de archivo está procesando.

## Parte E. Procesar múltiples archivos

Crea una lista que contenga los tres objetos anteriores.

Recorre la lista utilizando un bucle `for` y llama a la función `ejecutar_procesamiento()` para cada objeto.

### Salida esperada

```plain text
Nombre: ventas.csv
Tamaño: 15 MB
Procesando archivo CSV: ventas.csv
Leyendo registros separados por comas...

Nombre: sensores.json
Tamaño: 8 MB
Procesando archivo JSON: sensores.json
Extrayendo propiedades de los objetos JSON...

Nombre: logs.txt
Tamaño: 25 MB
Procesando archivo TXT: logs.txt
Leyendo líneas y realizando limpieza básica...
```

## Parte F. Ampliación del sistema

La empresa comienza a recibir archivos de un nuevo formato: **XML**.

Debes incorporar una nueva clase llamada `ArchivoXML` que herede de `ArchivoDatos`.

Esta clase debe sobrescribir `procesar()` para mostrar:

```plain text
Procesando archivo XML: configuracion.xml
Analizando etiquetas y atributos XML...
```

Crea un objeto `ArchivoXML`, añádelo a la lista anterior y comprueba que puede procesarse correctamente.

**Condición importante:** No puedes modificar la función `ejecutar_procesamiento()` para incorporar el nuevo formato.

## Preguntas 

20. ¿Qué métodos heredan las clases hijas de `ArchivoDatos`?
21. ¿Por qué las subclases sobrescriben el método `procesar()`?
22. ¿Dónde se aplica exactamente el polimorfismo en este ejercicio?
23. ¿Por qué no necesitamos utilizar `if` o `elif` para identificar cada tipo de archivo?
24. ¿Qué ventaja ofrece el polimorfismo cuando incorporamos la clase `ArchivoXML`?
---

> **Restricciones del ejercicio:** se permite herencia simple, sobrescritura de métodos, listas de objetos y funciones que reciben objetos como argumentos. No se permite utilizar `super()`, herencia múltiple ni estructuras condicionales para seleccionar el comportamiento de cada subclase.

**Nota:** No es necesario leer archivos reales del disco. El procesamiento se simulará mostrando los mensajes correspondientes mediante `print()`.

---

# Herencia Múltiple

> 📖 La herencia múltiple es la capacidad de una subclase de heredar de múltiples superclases. Esto conlleva un problema, y es que, si varias superclases tienen los mismos atributos o métodos, la subclase sólo podrá heredar de una de ellas. En estos casos Python dará prioridad a las clases más a la izquierda en el momento de la declaración de la subclase:

---

```python
class A:
    def __init__(self):
        print("Soy de clase A")

class B:
    def __init__(self):
        print("Soy de clase B")

class C(A,B):
    pass

c = C()
```
Salida:

```python
Soy de clase A
```
---

Si cambiamos la "B" por la "A":

```python
class A:
    def __init__(self):
        print("Soy de clase A")

class B:
    def __init__(self):
        print("Soy de clase B")

class C(B,A):
    pass

c = C()
```
Salida:

```python
Soy de clase B
```
---

 Para comprobar cómo se heredan todos los métodos de las superclases, podemos añadir algunos métodos específicos de clase, por ejemplo:

```python
class A:
    def __init__(self):
        print("Soy de clase A")
    def a(self):
        print("Este método lo heredo de A")

class B:
    def __init__(self):
        print("Soy de clase B")
    def b(self):
        print("Este método lo heredo de B")

class C(B,A):
    def c(self):
        print("Este método es de C")

c = C()
c.a()
```
Salida:

```python
Soy de clase B
Este método lo heredo de A
```
---

Por ejemplo

```python
c.b()
```
Salida:

```python
Este método lo heredo de B
```
---

otro ejemplo:

```python
c.c()
```
Salida:

```python
Este método es de C
```
---

## Mas ejemplos:

### Herencia múltiple simple:

```python
class Padre1:
    def saludar(self):
        print("Hola desde Padre1")

class Padre2:
    def despedir(self):
        print("Adiós desde Padre2")

class Hijo(Padre1, Padre2):
    pass

h = Hijo()
h.saludar()
h.despedir()

```
Salida:

```python
Hola desde Padre1
Adiós desde Padre2
```
---

### Herencia múltiple con atributos

```python
class Persona:
    def __init__(self, nombre):
        self.nombre = nombre

class Estudiante:
    def estudiar(self):
        print(f"{self.nombre} está estudiando.")

class Deportista:
    def entrenar(self):
        print(f"{self.nombre} está entrenando.")

class EstudianteDeportista(Persona, Estudiante, Deportista):
    print("No me interesa")

e = EstudianteDeportista("Carlos")
e.estudiar()
e.entrenar()

```
Salida:

```python
No me interesa
Carlos está estudiando.
Carlos está entrenando.
```
---

### Uso de `super()` en herencia múltiple

```python
class A:
    def accion(self):
        print("Acción en A")

class B(A):
    def accion(self):
        print("Acción en B")
        super().accion()

class C(A):
    def accion(self):
        print("Acción en C")
        super().accion()

class D(B, C):
    def accion(self):
        print("Acción en D")
        super().accion()

d = D()
d.accion()

```
Salida:

```python
Acción en D
Acción en B
Acción en C
Acción en A
```
> Utilizando la herencia múltiple podemos gestionar atributos y métodos heredados de varias clases a la vez.

---

## Ejemplo resuelto 1: `super()` en herencia múltiple — Un coche

> 📖
## Enunciado

Queremos representar un coche que tiene dos funcionalidades: **arrancar el motor** y **encender las luces**.

Para ello, utilizaremos cuatro clases:

- `Vehiculo`: clase padre que representa un vehículo.
- `Motor`: hereda de `Vehiculo`.
- `Luces`: hereda de `Vehiculo`.
- `Coche`: hereda de `Motor` y `Luces` (herencia múltiple).
El objetivo es comprobar cómo `super()` permite ejecutar los métodos de todas las clases siguiendo el orden establecido por Python.

## Diagrama de herencia

![Imagen](images/clase-20-herencia-y-polimorfismo/image-002.png)

![Imagen](images/clase-20-herencia-y-polimorfismo/image-003.png)

## Código completo

```python
class Vehiculo:
    def iniciar(self):
        print("Vehículo preparado")


class Motor(Vehiculo):
    def iniciar(self):
        print("Motor arrancado")
        super().iniciar()


class Luces(Vehiculo):
    def iniciar(self):
        print("Luces encendidas")
        super().iniciar()


class Coche(Motor, Luces):
    def iniciar(self):
        print("Iniciando coche")
        super().iniciar()


# Crear objeto
coche = Coche()

# Ejecutar método
coche.iniciar()
```

**Salida:**

```plain text
Iniciando coche
Motor arrancado
Luces encendidas
Vehículo preparado
```

![Imagen](images/clase-20-herencia-y-polimorfismo/image-004.png)

![Imagen](images/clase-20-herencia-y-polimorfismo/image-005.png)

## ¿Qué pasaría si eliminamos `super()` de `Motor`?

Modificamos únicamente esta clase:

```python
class Motor(Vehiculo):
    def iniciar(self):
        print("Motor arrancado")
        # Sin super()
```

Ahora la salida sería:

```plain text
Iniciando coche
Motor arrancado
```

Ni `Luces` ni `Vehiculo` ejecutarían sus métodos, porque la cadena de llamadas se interrumpe en `Motor`.

---

> 📖 En herencia múltiple, `super()` permite encadenar métodos de diferentes clases respetando el **MRO**. Para que funcione, las clases deben colaborar utilizando `super()`.
En este ejemplo, gracias a `super()`, el coche ejecuta las funcionalidades de `Motor`, `Luces` y `Vehiculo` sin tener que llamarlas individualmente desde `Coche`.

## Mismo ejemplo sin super()

Para conseguir el mismo resultado **sin utilizar ****`super()`**, debemos llamar explícitamente a los métodos de las clases que queremos ejecutar.

## Código sin `super()`

```python
class Vehiculo:
    def iniciar(self):
        print("Vehículo preparado")


class Motor(Vehiculo):
    def iniciar(self):
        print("Motor arrancado")


class Luces(Vehiculo):
    def iniciar(self):
        print("Luces encendidas")


class Coche(Motor, Luces):
    def iniciar(self):
        print("Iniciando coche")

        Motor.iniciar(self)
        Luces.iniciar(self)
        Vehiculo.iniciar(self)


# Crear objeto
coche = Coche()

# Ejecutar método
coche.iniciar()
```

**Salida:**

```plain text
Iniciando coche
Motor arrancado
Luces encendidas
Vehículo preparado
```

## ¿Qué diferencia existe?

En el código original, utilizábamos:

```python
class Coche(Motor, Luces):
    def iniciar(self):
        print("Iniciando coche")
        super().iniciar()
```

Python recorría automáticamente el MRO:

`Coche → Motor → Luces → Vehiculo → object`

En cambio, sin `super()`:

```python
class Coche(Motor, Luces):
    def iniciar(self):
        print("Iniciando coche")

        Motor.iniciar(self)
        Luces.iniciar(self)
        Vehiculo.iniciar(self)
```

Estamos indicando manualmente qué métodos ejecutar y en qué orden.

## ¿Por qué es preferible `super()`?

Imagina que añadimos una tercera funcionalidad:

```python
class GPS(Vehiculo):
    def iniciar(self):
        print("GPS activado")
```

Sin `super()`, tendríamos que modificar `Coche`:

```python
class Coche(Motor, Luces, GPS):
    def iniciar(self):
        print("Iniciando coche")

        Motor.iniciar(self)
        Luces.iniciar(self)
        GPS.iniciar(self)
        Vehiculo.iniciar(self)
```

Con una implementación cooperativa de `super()`, bastaría con modificar la herencia:

```python
class Coche(Motor, Luces, GPS):
    def iniciar(self):
        print("Iniciando coche")
        super().iniciar()
```

Esto funciona siempre que `Motor`, `Luces` y `GPS` utilicen también `super()` correctamente.

> 📖 Sin `super()`, podemos conseguir el mismo resultado mediante llamadas explícitas a los métodos, pero perdemos la principal ventaja de la herencia múltiple cooperativa: permitir que Python determine automáticamente el recorrido de métodos según el MRO.

## Ejemplo resuelto 2: Uso de `super()` en herencia múltiple: Dispositivos IoT

> 📖
## Enunciado

Una empresa de tecnología desarrolla un sistema para gestionar **dispositivos inteligentes IoT**.

Cada dispositivo puede incorporar distintas funcionalidades:

- **`Dispositivo`**: proporciona el funcionamiento básico común.
- **`Sensor`**: permite obtener mediciones.
- **`Conectividad`**: permite enviar datos a la nube.
- **`SensorInteligente`**: combina las funcionalidades anteriores mediante **herencia múltiple**.

## Estructura de clases

![Imagen](images/clase-20-herencia-y-polimorfismo/image-006.png)

`SensorInteligente` hereda de `Sensor` y de `Conectividad`, que a su vez comparten la clase padre `Dispositivo`.

## Paso 1: Crear la clase padre `Dispositivo`

```python
class Dispositivo:
    def ejecutar(self):
        print("4. Dispositivo: funcionamiento básico")
```

Esta clase contiene el método `ejecutar()`, que representa el comportamiento básico de cualquier dispositivo.

## Paso 2: Crear la clase `Sensor`

```python
class Sensor(Dispositivo):
    def ejecutar(self):
        print("2. Sensor: obtener mediciones")
        super().ejecutar()
```

La clase `Sensor` hereda de `Dispositivo` y sobrescribe el método `ejecutar()`.

La instrucción `super().ejecutar()` permite continuar la búsqueda y ejecución de `ejecutar()` en la **siguiente clase del MRO**.

> **Importante:** `super()` no significa necesariamente «llamar a la clase padre directa». La siguiente clase depende del MRO del objeto utilizado.

## Paso 3: Crear la clase `Conectividad`

```python
class Conectividad(Dispositivo):
    def ejecutar(self):
        print("3. Conectividad: enviar datos a la nube")
        super().ejecutar()
```

También hereda directamente de `Dispositivo`. Primero ejecuta su propio código y después continúa la cadena con `super()`.

## Paso 4: Crear la clase `SensorInteligente`

```python
class SensorInteligente(Sensor, Conectividad):
    def ejecutar(self):
        print("1. SensorInteligente: iniciar operación")
        super().ejecutar()
```

La declaración `class SensorInteligente(Sensor, Conectividad):` establece una **herencia múltiple**. Python utiliza la estructura de herencia y el orden de las clases base para calcular el MRO.

## Paso 5: Código completo

```python
class Dispositivo:
    def ejecutar(self):
        print("4. Dispositivo: funcionamiento básico")


class Sensor(Dispositivo):
    def ejecutar(self):
        print("2. Sensor: obtener mediciones")
        super().ejecutar()


class Conectividad(Dispositivo):
    def ejecutar(self):
        print("3. Conectividad: enviar datos a la nube")
        super().ejecutar()


class SensorInteligente(Sensor, Conectividad):
    def ejecutar(self):
        print("1. SensorInteligente: iniciar operación")
        super().ejecutar()


# Crear objeto
sensor = SensorInteligente()

# Ejecutar
sensor.ejecutar()
```

**Salida esperada:**

```plain text
1. SensorInteligente: iniciar operación
2. Sensor: obtener mediciones
3. Conectividad: enviar datos a la nube
4. Dispositivo: funcionamiento básico
```

## Paso 6: Comprender el recorrido de `super()`

Al invocar `sensor.ejecutar()` ocurre lo siguiente:

25. **`SensorInteligente.ejecutar()`** imprime «iniciar operación» y llama a `super()`.
26. **`Sensor.ejecutar()`** imprime «obtener mediciones» y llama a `super()`.
27. **`Conectividad.ejecutar()`** imprime «enviar datos a la nube» y llama a `super()`.
28. **`Dispositivo.ejecutar()`** imprime «funcionamiento básico» y finaliza la cadena.
**Recorrido de llamadas:**

```plain text
SensorInteligente → Sensor → Conectividad → Dispositivo
```

### ¿Por qué `super()` en `Sensor` ejecuta `Conectividad` y no `Dispositivo`?

Aunque `Sensor` hereda directamente de `Dispositivo`, cuando el objeto es de tipo `SensorInteligente`, Python sigue el MRO de esta última clase:

```python
print(SensorInteligente.__mro__)
```

**Resultado simplificado:**

```plain text
SensorInteligente → Sensor → Conectividad → Dispositivo → object
```

Por eso, dentro de `Sensor`, `super().ejecutar()` continúa con `Conectividad.ejecutar()`.

## Paso 7: ¿Qué sucede si no utilizamos `super()`?

Supongamos que sustituimos `super()` en `Sensor` por una llamada directa a `Dispositivo`:

```python
class Sensor(Dispositivo):
    def ejecutar(self):
        print("2. Sensor: obtener mediciones")
        Dispositivo.ejecutar(self)
```

Manteniendo el resto de las clases del ejemplo, la salida sería:

```plain text
1. SensorInteligente: iniciar operación
2. Sensor: obtener mediciones
4. Dispositivo: funcionamiento básico
```

**¿Qué ha pasado?** No se ha ejecutado `Conectividad.ejecutar()`, porque la llamada directa a `Dispositivo` **interrumpe la cadena cooperativa del MRO**. Además, en jerarquías más complejas, llamar directamente a los padres puede provocar ejecuciones duplicadas.

## Ejercicio de comprobación

¿Qué sucede si cambiamos el orden de herencia?

```python
class SensorInteligente(Conectividad, Sensor):
    def ejecutar(self):
        print("1. SensorInteligente: iniciar operación")
        super().ejecutar()
```

**Pregunta:** ¿Cuál sería ahora el orden de ejecución?

**Respuesta:**

```plain text
SensorInteligente → Conectividad → Sensor → Dispositivo → object
```

La salida sería:

```plain text
1. SensorInteligente: iniciar operación
3. Conectividad: enviar datos a la nube
2. Sensor: obtener mediciones
4. Dispositivo: funcionamiento básico
```

> **Nota:** Los números de las frases son etiquetas escritas en los `print()` para el primer orden de herencia. Al invertir las clases base, se conservan esas etiquetas, aunque el orden real cambia.

> 📖 En herencia múltiple, **`super()`**** permite que varias clases colaboren ejecutando sus métodos en el orden establecido por el MRO**. La idea fundamental es que **`super()`**** no llama necesariamente al padre directo; continúa con el siguiente método del MRO**.
Para que este mecanismo funcione de forma cooperativa, los métodos de las clases participantes deben ser compatibles y utilizar `super()` de manera consistente.

---

> **Ejercicio 3**. *Ejemplos resueltos para ****revisar, corregir y mejorar**** añadiendo nuevos atributos, métodos y herencias.*
### 3.1.  Polimorfismo: El "Botón Mágico”

Imagina que tienes un botón mágico que, al presionarlo, hace que diferentes objetos hagan su "sonido" característico. Un perro ladra, un gato maúlla y un pato cuaquea. No tienes que saber de antemano qué animal es, ¡el botón simplemente le dice "haz tu sonido" y cada uno lo hace a su manera!

En programación, el **polimorfismo** significa que objetos de diferentes tipos pueden responder a la misma "orden" (o método) de maneras diferentes, pero adecuadas a su propio tipo.

**Concepto Clave:** Tener un método con el mismo nombre en diferentes clases, y cada clase lo implementa a su manera.

```python
# Nuestro plano general para cualquier animal
class Animal:
    def hacer_sonido(self):
        # Este es un sonido genérico, cada animal lo cambiará
        pass

# Nuestro plano para perros
class Perro(Animal): # Perro es un tipo de Animal
    def hacer_sonido(self):
        return "¡Guau! ¡Guau!"

# Nuestro plano para gatos
class Gato(Animal): # Gato es un tipo de Animal
    def hacer_sonido(self):
        return "¡Miau! ¡Miau!"

# Nuestro plano para patos
class Pato(Animal): # Pato es un tipo de Animal
    def hacer_sonido(self):
        return "¡Cuac! ¡Cuac!"

# --- Demostración del Polimorfismo ---

# Creamos algunos animales (instancias)
mi_perro = Perro()
mi_gato = Gato()
mi_pato = Pato()

# Los ponemos todos en una lista, ¡sin importar el tipo exacto!
animales_en_el_zoo = [mi_perro, mi_gato, mi_pato]

print("--- El botón mágico para hacer sonidos ---")

# Ahora, recorremos la lista y le decimos a cada animal: "¡Haz tu sonido!"
# No necesitamos saber si es un perro, gato o pato.
# Cada uno sabe cómo responder a 'hacer_sonido'.
for animal in animales_en_el_zoo:
    print(f"El animal hace: {animal.hacer_sonido()}")

print("\n--- Salida Esperada ---")
print("El animal hace: ¡Guau! ¡Guau!")
print("El animal hace: ¡Miau! ¡Miau!")
print("El animal hace: ¡Cuac! ¡Cuac!")
```

> **¿Por qué es útil el Polimorfismo?**
- **Código más limpio:** No tienes que escribir `if es_perro: haz_guau() elif es_gato: haz_miau()`. Simplemente dices `animal.hacer_sonido()`.
- **Fácil de expandir:** Si mañana añades una clase `Vaca` con su `hacer_sonido()`, tu "botón mágico" (el bucle `for`) seguirá funcionando sin cambios.

### 3.2. Herencia Múltiple: El "Súper Héroe con Doble Poder”

Imagina que quieres crear un nuevo súper héroe que tiene poderes de dos súper héroes diferentes. Por ejemplo, quieres un héroe que pueda volar (como Superman) y que pueda lanzar telarañas (como Spiderman).

La **herencia múltiple** en Python permite que una clase (tu nuevo súper héroe) herede características (atributos y métodos) de *más de una* clase "padre" (Superman y Spiderman).

```python
# Clase Padre 1: Héroe Volador
class HeroeVolador:
    def __init__(self):
        print("Poder: Capacidad de Volar!")

    def volar(self):
        return "Estoy volando por el cielo."

# Clase Padre 2: Héroe Lanzador de Telarañas
class HeroeTelarana:
    def __init__(self):
        print("Poder: Capacidad de Lanzar Telarañas!")

    def lanzar_telarana(self):
        return "¡Zas! Telaraña lanzada."

# Clase Hija: Nuestro Súper Héroe con doble poder
# Hereda de HeroeVolador Y HeroeTelarana
class SúperHeroeCombinado(HeroeVolador, HeroeTelarana):
    def __init__(self, nombre):
        # Llamar a los constructores de las clases padre
        # En herencia múltiple, se llama el constructor de la primera clase listada
        super().__init__() # Llama al __init__ de HeroeVolador en este caso
        HeroeTelarana.__init__(self) # Debemos llamar explícitamente al otro constructor si tiene uno.

        self.nombre = nombre
        print(f"¡{self.nombre} ha nacido con poderes combinados!")

    def presentarse(self):
        return f"Hola, soy {self.nombre} y tengo poderes de volar y lanzar telarañas."

# --- Demostración de la Herencia Múltiple ---

# Creamos una instancia de nuestro Súper Héroe Combinado
mi_super_heroe = SúperHeroeCombinado("Capitán Combinado")

print(f"\n{mi_super_heroe.presentarse()}")
print(f"¡Mira, puede! {mi_super_heroe.volar()}")
print(f"¡Y también puede! {mi_super_heroe.lanzar_telarana()}")

print("\n--- Salida Esperada ---")
print("Poder: Capacidad de Volar!")
print("Poder: Capacidad de Lanzar Telarañas!")
print("¡Capitán Combinado ha nacido con poderes combinados!")
print("Hola, soy Capitán Combinado y tengo poderes de volar y lanzar telarañas.")
print("¡Mira, puede! Estoy volando por el cielo.")
print("¡Y también puede! ¡Zas! Telaraña lanzada.")
```

# Ejercicios propuestos

## Ejercicio P5: Sistema de vehículos inteligentes con herencia múltiple

> 📖
## 📌 Enunciado

Una empresa de logística está desarrollando una plataforma para gestionar una flota de vehículos inteligentes. Estos vehículos combinan diferentes tecnologías, como sistemas de geolocalización GPS, conectividad a Internet y sensores de diagnóstico.

La empresa necesita desarrollar una aplicación utilizando **Programación Orientada a Objetos (POO)** que permita representar estos vehículos y sus funcionalidades.

Debes implementar una solución utilizando **herencia múltiple de atributos y métodos**, incorporando también el uso de `super()`.

## Parte A. Crear las clases base

Debes crear las siguientes cuatro clases independientes.

| Clase | Atributos | Métodos |
| --- | --- | --- |
| `Vehiculo` | `matricula`, `modelo` | `mostrar_informacion()` |
| `SistemaGPS` | `latitud`, `longitud` | `mostrar_ubicacion()` |
| `SistemaConectividad` | `direccion_ip`, `conectado` | `mostrar_conexion()` |
| `SistemaDiagnostico` | `nivel_bateria`, `temperatura_motor` | `mostrar_diagnostico()` |

Cada clase debe implementar su propio constructor `__init__()` para inicializar los atributos correspondientes. Los métodos deben mostrar en pantalla la información de los atributos de cada clase.

## Parte B. Crear una clase mediante herencia múltiple

Crea una clase llamada `VehiculoInteligente` que herede simultáneamente de las cuatro clases anteriores. La declaración debe ser:

```python
class VehiculoInteligente(
    Vehiculo,
    SistemaGPS,
    SistemaConectividad,
    SistemaDiagnostico
):
    pass
```

Sustituye `pass` por la implementación necesaria. 

La nueva clase debe incorporar un atributo propio:

- `identificador_flota`: identificador único del vehículo dentro de la flota.
Además, debe implementar el método `mostrar_estado_completo()`, que permita visualizar toda la información del vehículo utilizando los métodos heredados.

## Parte C. Aplicar `super()` en herencia múltiple

Modifica los constructores de las cuatro clases base para que utilicen `super().__init__()` y permitan inicializar correctamente todos los atributos cuando se cree un objeto `VehiculoInteligente`.

Para conseguirlo, utiliza **inicialización cooperativa**: cada constructor recibe sus propios atributos y transmite los restantes al siguiente constructor mediante `super()`.

Puedes utilizar `**kwargs` para pasar los argumentos que corresponden a las demás clases.

**Ejemplo orientativo:**

```python
class Vehiculo:
    def __init__(self, matricula, modelo, **kwargs):
        self.matricula = matricula
        self.modelo = modelo
        super().__init__(**kwargs)
```

**Importante:** En este ejercicio no debes llamar directamente a los constructores de las clases base utilizando expresiones como `Vehiculo.__init__(self, ...)`. Debes utilizar `super()` para respetar el orden de resolución de métodos de Python.

## Parte D. Crear objetos

Crea dos objetos de la clase `VehiculoInteligente` con los siguientes datos:

| Atributo | Vehículo 1 | Vehículo 2 |
| --- | --- | --- |
| `identificador_flota` | FLT-001 | FLT-002 |
| `matricula` | 1234-ABC | 5678-DEF |
| `modelo` | Tesla Model 3 | Mercedes eSprinter |
| `latitud` | 40.4168 | 41.3874 |
| `longitud` | -3.7038 | 2.1686 |
| `direccion_ip` | 192.168.1.10 | 192.168.1.11 |
| `conectado` | True | False |
| `nivel_bateria` | 85 | 42 |
| `temperatura_motor` | 45 | 65 |

## Parte E. Utilizar los métodos heredados

Para cada vehículo, ejecuta los siguientes métodos:

```python
vehiculo1.mostrar_informacion()
vehiculo1.mostrar_ubicacion()
vehiculo1.mostrar_conexion()
vehiculo1.mostrar_diagnostico()
vehiculo1.mostrar_estado_completo()
```

Comprueba que el objeto puede acceder a los atributos y métodos definidos en todas las clases base.

### Salida esperada

Al ejecutar `vehiculo1.mostrar_estado_completo()`, el resultado debe ser similar al siguiente:

```plain text
====================================
    ESTADO DEL VEHÍCULO INTELIGENTE
====================================

Identificador: FLT-001

--- INFORMACIÓN DEL VEHÍCULO ---
Matrícula: 1234-ABC
Modelo: Tesla Model 3

--- SISTEMA GPS ---
Latitud: 40.4168
Longitud: -3.7038

--- CONECTIVIDAD ---
Dirección IP: 192.168.1.10
Estado: Conectado

--- DIAGNÓSTICO ---
Nivel de batería: 85%
Temperatura del motor: 45 °C
```

## Parte F. Investigar el orden de resolución de métodos (MRO)

Python utiliza un mecanismo llamado *Method Resolution Order* (MRO) para determinar el orden en el que busca y ejecuta métodos cuando existe herencia múltiple.

Ejecuta:

```python
print(VehiculoInteligente.__mro__)
```

Después, realiza lo siguiente:

29. Identifica las clases que aparecen en el resultado.
30. Comprueba si el orden coincide con el utilizado en la declaración de `VehiculoInteligente`.
31. Explica qué papel desempeña `object` en la cadena de herencia.
32. Explica por qué es importante utilizar `super()` cuando varias clases participan en la inicialización de un objeto.
## Parte G. Ampliación: Sobrescritura de métodos con `super()`

Añade un método llamado `mostrar_informacion()` a la clase `VehiculoInteligente`, sobrescribiendo el método heredado de `Vehiculo`.

El nuevo método debe:

33. Ejecutar primero el método original `mostrar_informacion()` de la clase base utilizando `super()`.
34. Mostrar después el identificador de la flota.
La salida esperada será:

```plain text
Matrícula: 1234-ABC
Modelo: Tesla Model 3
Identificador de flota: FLT-001
```

Comprueba qué sucede cuando ejecutas:

```python
vehiculo1.mostrar_informacion()
```

---

## Restricciones del ejercicio

- Debes utilizar al menos **cuatro clases base** y una clase hija con herencia múltiple.
- Todas las clases base deben definir atributos y métodos propios.
- Debes utilizar `super()` para inicializar los atributos mediante herencia múltiple cooperativa.
- Debes aplicar sobrescritura de métodos en la parte G.
- Debes comprobar el orden de resolución de métodos mediante `__mro__`.
- No debes utilizar librerías externas.
- No es necesario conectarse a vehículos reales ni implementar sistemas GPS o comunicaciones reales: todo el funcionamiento será simulado.
## Ejercicio P6: Refactorización de un sistema de incidencias informáticas

> 📖
## 📌 Enunciado

El departamento de informática de una empresa utiliza un programa para gestionar incidencias de sus empleados. Las incidencias pueden ser de **hardware**, **software** o **redes**, y cada tipo necesita una respuesta diferente.

El programa actual funciona, pero su estructura es especialmente difícil de mantener: guarda la información en **listas paralelas**, repite bloques enteros de instrucciones, mezcla la presentación con la lógica de negocio y utiliza condiciones anidadas innecesarias.

**Tu tarea consiste en refactorizarlo mediante Programación Orientada a Objetos (POO)**, aplicando herencia múltiple, polimorfismo y `super()`. El programa refactorizado debe producir la misma información que el original.

> **Importante:** No debes resolver el ejercicio creando únicamente una clase grande. Debes distribuir los atributos y métodos entre las clases indicadas.

## Parte A. Analizar el código original

**Archivo:** `incidencias.py`

```python
# Programa original: funciona, pero está muy mal organizado.
# NO debes corregirlo todavía: primero ejecútalo y analízalo.

numeros = [101, 102, 103, 104]
empleados = ["Ana", "Luis", "Marta", "Pedro"]
tipos = ["hardware", "software", "redes", "software"]
prioridades = ["alta", "media", "alta", "baja"]
descripciones = [
    "El ordenador no enciende",
    "La aplicación se bloquea",
    "No hay conexión a Internet",
    "No puedo actualizar el programa"
]

posicion = 0

while posicion < len(numeros):
    numero_actual = numeros[posicion]
    nombre_actual = empleados[posicion]
    problema_actual = descripciones[posicion]
    tipo_actual = tipos[posicion]
    prioridad_actual = prioridades[posicion]

    # Datos comunes, repetidos para cada tipo de incidencia.
    if tipo_actual == "hardware":
        print("-----------------------------")
        print("Incidencia:", numero_actual)
        print("Empleado:", nombre_actual)
        print("Descripción:", problema_actual)

        if prioridad_actual == "alta":
            texto_prioridad = "Prioridad: ALTA - atención urgente"
        else:
            if prioridad_actual == "media":
                texto_prioridad = "Prioridad: MEDIA - atención normal"
            else:
                texto_prioridad = "Prioridad: BAJA - atención no urgente"
        print(texto_prioridad)
        print("Solución: revisar componentes físicos")
        print("Incidencia registrada")

    else:
        if tipo_actual == "software":
            print("-----------------------------")
            print("Incidencia:", numero_actual)
            print("Empleado:", nombre_actual)
            print("Descripción:", problema_actual)

            # La misma lógica de prioridad vuelve a escribirse.
            if prioridad_actual == "alta":
                print("Prioridad: ALTA - atención urgente")
            elif prioridad_actual == "media":
                print("Prioridad: MEDIA - atención normal")
            else:
                print("Prioridad: BAJA - atención no urgente")

            print("Solución: comprobar y actualizar la aplicación")
            print("Incidencia registrada")

        else:
            if tipo_actual == "redes":
                print("-----------------------------")
                print("Incidencia:", numero_actual)
                print("Empleado:", nombre_actual)
                print("Descripción:", problema_actual)

                # Una tercera copia del mismo procesamiento.
                if prioridad_actual == "alta":
                    print("Prioridad: ALTA - atención urgente")
                elif prioridad_actual == "media":
                    print("Prioridad: MEDIA - atención normal")
                else:
                    print("Prioridad: BAJA - atención no urgente")

                print("Solución: verificar la conexión de red")
                print("Incidencia registrada")

    posicion = posicion + 1
```

Antes de modificarlo, **ejecuta el programa y verifica su salida**. Después, identifica: ¿qué instrucciones son comunes a todas las incidencias?, ¿qué bloques se han copiado tres veces?, ¿qué ocurre si las listas paralelas dejan de tener la misma longitud?, ¿qué instrucciones dependen de la prioridad? y ¿cuáles dependen del tipo de incidencia?

> **Importante:** No debes añadir nuevas funcionalidades ni cambiar los mensajes. El reto consiste en **conservar el comportamiento y mejorar la estructura**.

## Parte B. Crear dos clases base

Crea estas **dos clases independientes**:

| Clase | Atributos | Métodos |
| --- | --- | --- |
| `Incidencia` | `numero`, `empleado`, `descripcion` | `mostrar_informacion()`, `resolver()` |
| `GestionPrioridad` | `prioridad` | `mostrar_prioridad()` |

La clase `Incidencia` debe inicializar sus tres atributos. Su método `mostrar_informacion()` debe mostrar el número, el empleado y la descripción. El método `resolver()` debe mostrar inicialmente `Solución: revisión general de la incidencia`.

La clase `GestionPrioridad` debe inicializar `prioridad` y su método `mostrar_prioridad()` debe mostrar el mensaje correspondiente a `alta`, `media` o `baja`, tal como aparece en el programa original.

## Parte C. Aplicar herencia múltiple

Crea la clase `TicketSoporte`, que herede de ambas clases base:

```python
class TicketSoporte(Incidencia, GestionPrioridad):
    pass
```

Sustituye `pass` e implementa un constructor que permita inicializar los cuatro atributos heredados. Para mantener el ejercicio en un nivel básico, puedes llamar explícitamente a los constructores de las dos clases base:

```python
Incidencia.__init__(self, numero, empleado, descripcion)
GestionPrioridad.__init__(self, prioridad)
```

Añade un método `mostrar_detalles()` que ejecute `mostrar_informacion()` y `mostrar_prioridad()` para mostrar los datos comunes de cada ticket.

## Parte D. Crear tres clases especializadas

Crea las siguientes clases, todas hijas de `TicketSoporte`:

- `TicketHardware`
- `TicketSoftware`
- `TicketRedes`
Cada clase debe **sobrescribir** el método `resolver()` con el mensaje que le corresponda:

| Clase | Mensaje de `resolver()` |
| --- | --- |
| `TicketHardware` | `Solución: revisar componentes físicos` |
| `TicketSoftware` | `Solución: comprobar y actualizar la aplicación` |
| `TicketRedes` | `Solución: verificar la conexión de red` |

No repitas los atributos ni los métodos comunes en estas clases.

## Parte E. Reutilizar métodos con `super()`

En cada una de las tres clases especializadas, sobrescribe `mostrar_detalles()` para que:

35. Ejecute el método heredado `mostrar_detalles()` mediante `super()`.
36. Ejecute `self.resolver()`.
37. Muestre `Incidencia registrada`.
**Pista:** el comienzo del método será:

```python
def mostrar_detalles(self):
    super().mostrar_detalles()
    # Completa aquí las instrucciones restantes
```

En esta parte, `super()` se emplea para **reutilizar el método heredado**; no es necesario usarlo para coordinar los constructores de las dos clases base.

## Parte F. Aplicar polimorfismo

Crea una función llamada `atender_incidencia(ticket)` que reciba un objeto de cualquiera de las tres clases especializadas y ejecute:

```python
ticket.mostrar_detalles()
```

**Condición:** la función no debe utilizar `if`, `elif`, `type()` ni `isinstance()` para identificar la clase del ticket.

Crea cuatro objetos correspondientes a las cuatro incidencias del programa original, guárdalos en una lista y recórrela con un `for` para llamar a `atender_incidencia()`.

### Salida esperada

```plain text
Incidencia: 101
Empleado: Ana
Descripción: El ordenador no enciende
Prioridad: ALTA - atención urgente
Solución: revisar componentes físicos
Incidencia registrada
-----------------------------
Incidencia: 102
Empleado: Luis
Descripción: La aplicación se bloquea
Prioridad: MEDIA - atención normal
Solución: comprobar y actualizar la aplicación
Incidencia registrada
-----------------------------
Incidencia: 103
Empleado: Marta
Descripción: No hay conexión a Internet
Prioridad: ALTA - atención urgente
Solución: verificar la conexión de red
Incidencia registrada
-----------------------------
Incidencia: 104
Empleado: Pedro
Descripción: No puedo actualizar el programa
Prioridad: BAJA - atención no urgente
Solución: comprobar y actualizar la aplicación
Incidencia registrada
```

> Puedes mostrar la línea separadora antes de cada ticket, como en el código original. Lo importante es conservar los mensajes y el orden de la información.

## Parte G. Ampliación

La empresa empieza a recibir incidencias de **seguridad informática**.

Crea `TicketSeguridad` como nueva subclase de `TicketSoporte`. Debe sobrescribir `resolver()` para mostrar:

```plain text
Solución: comprobar accesos y cambiar credenciales
```

Crea un ticket de seguridad con estos datos:

- Número: `105`
- Empleado: `Sara`
- Descripción: `Se ha detectado un acceso sospechoso`
- Prioridad: `alta`
Añade el objeto a la lista y comprueba que puede atenderse **sin modificar ****`atender_incidencia()`**.

## Restricciones

- Utiliza **dos clases base**, una clase que aplique **herencia múltiple** y al menos **tres clases especializadas**.
- Utiliza atributos, constructores y métodos heredados.
- Aplica sobrescritura de métodos y `super()`.
- Aplica polimorfismo en la función que atiende los tickets.
- No utilices condiciones para distinguir clases de tickets durante su atención.
- No utilices librerías externas ni bases de datos.
- Simula la atención mediante mensajes `print()`; no es necesario resolver incidencias reales.
> **Ejercicio 3**. *Ejemplos resueltos para ****revisar, corregir y mejorar**** añadiendo nuevos atributos, métodos y herencias.*
### 3.1.  Polimorfismo: El "Botón Mágico”

Imagina que tienes un botón mágico que, al presionarlo, hace que diferentes objetos hagan su "sonido" característico. Un perro ladra, un gato maúlla y un pato cuaquea. No tienes que saber de antemano qué animal es, ¡el botón simplemente le dice "haz tu sonido" y cada uno lo hace a su manera!

En programación, el **polimorfismo** significa que objetos de diferentes tipos pueden responder a la misma "orden" (o método) de maneras diferentes, pero adecuadas a su propio tipo.

**Concepto Clave:** Tener un método con el mismo nombre en diferentes clases, y cada clase lo implementa a su manera.

```python
# Nuestro plano general para cualquier animal
class Animal:
    def hacer_sonido(self):
        # Este es un sonido genérico, cada animal lo cambiará
        pass

# Nuestro plano para perros
class Perro(Animal): # Perro es un tipo de Animal
    def hacer_sonido(self):
        return "¡Guau! ¡Guau!"

# Nuestro plano para gatos
class Gato(Animal): # Gato es un tipo de Animal
    def hacer_sonido(self):
        return "¡Miau! ¡Miau!"

# Nuestro plano para patos
class Pato(Animal): # Pato es un tipo de Animal
    def hacer_sonido(self):
        return "¡Cuac! ¡Cuac!"

# --- Demostración del Polimorfismo ---

# Creamos algunos animales (instancias)
mi_perro = Perro()
mi_gato = Gato()
mi_pato = Pato()

# Los ponemos todos en una lista, ¡sin importar el tipo exacto!
animales_en_el_zoo = [mi_perro, mi_gato, mi_pato]

print("--- El botón mágico para hacer sonidos ---")

# Ahora, recorremos la lista y le decimos a cada animal: "¡Haz tu sonido!"
# No necesitamos saber si es un perro, gato o pato.
# Cada uno sabe cómo responder a 'hacer_sonido'.
for animal in animales_en_el_zoo:
    print(f"El animal hace: {animal.hacer_sonido()}")

print("\n--- Salida Esperada ---")
print("El animal hace: ¡Guau! ¡Guau!")
print("El animal hace: ¡Miau! ¡Miau!")
print("El animal hace: ¡Cuac! ¡Cuac!")
```

> **¿Por qué es útil el Polimorfismo?**
- **Código más limpio:** No tienes que escribir `if es_perro: haz_guau() elif es_gato: haz_miau()`. Simplemente dices `animal.hacer_sonido()`.
- **Fácil de expandir:** Si mañana añades una clase `Vaca` con su `hacer_sonido()`, tu "botón mágico" (el bucle `for`) seguirá funcionando sin cambios.

### 3.2. Herencia Múltiple: El "Súper Héroe con Doble Poder”

Imagina que quieres crear un nuevo súper héroe que tiene poderes de dos súper héroes diferentes. Por ejemplo, quieres un héroe que pueda volar (como Superman) y que pueda lanzar telarañas (como Spiderman).

La **herencia múltiple** en Python permite que una clase (tu nuevo súper héroe) herede características (atributos y métodos) de *más de una* clase "padre" (Superman y Spiderman).

```python
# Clase Padre 1: Héroe Volador
class HeroeVolador:
    def __init__(self):
        print("Poder: Capacidad de Volar!")

    def volar(self):
        return "Estoy volando por el cielo."

# Clase Padre 2: Héroe Lanzador de Telarañas
class HeroeTelarana:
    def __init__(self):
        print("Poder: Capacidad de Lanzar Telarañas!")

    def lanzar_telarana(self):
        return "¡Zas! Telaraña lanzada."

# Clase Hija: Nuestro Súper Héroe con doble poder
# Hereda de HeroeVolador Y HeroeTelarana
class SúperHeroeCombinado(HeroeVolador, HeroeTelarana):
    def __init__(self, nombre):
        # Llamar a los constructores de las clases padre
        # En herencia múltiple, se llama el constructor de la primera clase listada
        super().__init__() # Llama al __init__ de HeroeVolador en este caso
        HeroeTelarana.__init__(self) # Debemos llamar explícitamente al otro constructor si tiene uno.

        self.nombre = nombre
        print(f"¡{self.nombre} ha nacido con poderes combinados!")

    def presentarse(self):
        return f"Hola, soy {self.nombre} y tengo poderes de volar y lanzar telarañas."

# --- Demostración de la Herencia Múltiple ---

# Creamos una instancia de nuestro Súper Héroe Combinado
mi_super_heroe = SúperHeroeCombinado("Capitán Combinado")

print(f"\n{mi_super_heroe.presentarse()}")
print(f"¡Mira, puede! {mi_super_heroe.volar()}")
print(f"¡Y también puede! {mi_super_heroe.lanzar_telarana()}")

print("\n--- Salida Esperada ---")
print("Poder: Capacidad de Volar!")
print("Poder: Capacidad de Lanzar Telarañas!")
print("¡Capitán Combinado ha nacido con poderes combinados!")
print("Hola, soy Capitán Combinado y tengo poderes de volar y lanzar telarañas.")
print("¡Mira, puede! Estoy volando por el cielo.")
print("¡Y también puede! ¡Zas! Telaraña lanzada.")
```

# Ejercicios propuestos

## Ejercicio P5: Sistema de vehículos inteligentes con herencia múltiple

> 📖
## 📌 Enunciado

Una empresa de logística está desarrollando una plataforma para gestionar una flota de vehículos inteligentes. Estos vehículos combinan diferentes tecnologías, como sistemas de geolocalización GPS, conectividad a Internet y sensores de diagnóstico.

La empresa necesita desarrollar una aplicación utilizando **Programación Orientada a Objetos (POO)** que permita representar estos vehículos y sus funcionalidades.

Debes implementar una solución utilizando **herencia múltiple de atributos y métodos**, incorporando también el uso de `super()`.

## Parte A. Crear las clases base

Debes crear las siguientes cuatro clases independientes.

| Clase | Atributos | Métodos |
| --- | --- | --- |
| `Vehiculo` | `matricula`, `modelo` | `mostrar_informacion()` |
| `SistemaGPS` | `latitud`, `longitud` | `mostrar_ubicacion()` |
| `SistemaConectividad` | `direccion_ip`, `conectado` | `mostrar_conexion()` |
| `SistemaDiagnostico` | `nivel_bateria`, `temperatura_motor` | `mostrar_diagnostico()` |

Cada clase debe implementar su propio constructor `__init__()` para inicializar los atributos correspondientes. Los métodos deben mostrar en pantalla la información de los atributos de cada clase.

## Parte B. Crear una clase mediante herencia múltiple

Crea una clase llamada `VehiculoInteligente` que herede simultáneamente de las cuatro clases anteriores. La declaración debe ser:

```python
class VehiculoInteligente(
    Vehiculo,
    SistemaGPS,
    SistemaConectividad,
    SistemaDiagnostico
):
    pass
```

Sustituye `pass` por la implementación necesaria. 

La nueva clase debe incorporar un atributo propio:

- `identificador_flota`: identificador único del vehículo dentro de la flota.
Además, debe implementar el método `mostrar_estado_completo()`, que permita visualizar toda la información del vehículo utilizando los métodos heredados.

## Parte C. Aplicar `super()` en herencia múltiple

Modifica los constructores de las cuatro clases base para que utilicen `super().__init__()` y permitan inicializar correctamente todos los atributos cuando se cree un objeto `VehiculoInteligente`.

Para conseguirlo, utiliza **inicialización cooperativa**: cada constructor recibe sus propios atributos y transmite los restantes al siguiente constructor mediante `super()`.

Puedes utilizar `**kwargs` para pasar los argumentos que corresponden a las demás clases.

**Ejemplo orientativo:**

```python
class Vehiculo:
    def __init__(self, matricula, modelo, **kwargs):
        self.matricula = matricula
        self.modelo = modelo
        super().__init__(**kwargs)
```

**Importante:** En este ejercicio no debes llamar directamente a los constructores de las clases base utilizando expresiones como `Vehiculo.__init__(self, ...)`. Debes utilizar `super()` para respetar el orden de resolución de métodos de Python.

## Parte D. Crear objetos

Crea dos objetos de la clase `VehiculoInteligente` con los siguientes datos:

| Atributo | Vehículo 1 | Vehículo 2 |
| --- | --- | --- |
| `identificador_flota` | FLT-001 | FLT-002 |
| `matricula` | 1234-ABC | 5678-DEF |
| `modelo` | Tesla Model 3 | Mercedes eSprinter |
| `latitud` | 40.4168 | 41.3874 |
| `longitud` | -3.7038 | 2.1686 |
| `direccion_ip` | 192.168.1.10 | 192.168.1.11 |
| `conectado` | True | False |
| `nivel_bateria` | 85 | 42 |
| `temperatura_motor` | 45 | 65 |

## Parte E. Utilizar los métodos heredados

Para cada vehículo, ejecuta los siguientes métodos:

```python
vehiculo1.mostrar_informacion()
vehiculo1.mostrar_ubicacion()
vehiculo1.mostrar_conexion()
vehiculo1.mostrar_diagnostico()
vehiculo1.mostrar_estado_completo()
```

Comprueba que el objeto puede acceder a los atributos y métodos definidos en todas las clases base.

### Salida esperada

Al ejecutar `vehiculo1.mostrar_estado_completo()`, el resultado debe ser similar al siguiente:

```plain text
====================================
    ESTADO DEL VEHÍCULO INTELIGENTE
====================================

Identificador: FLT-001

--- INFORMACIÓN DEL VEHÍCULO ---
Matrícula: 1234-ABC
Modelo: Tesla Model 3

--- SISTEMA GPS ---
Latitud: 40.4168
Longitud: -3.7038

--- CONECTIVIDAD ---
Dirección IP: 192.168.1.10
Estado: Conectado

--- DIAGNÓSTICO ---
Nivel de batería: 85%
Temperatura del motor: 45 °C
```

## Parte F. Investigar el orden de resolución de métodos (MRO)

Python utiliza un mecanismo llamado *Method Resolution Order* (MRO) para determinar el orden en el que busca y ejecuta métodos cuando existe herencia múltiple.

Ejecuta:

```python
print(VehiculoInteligente.__mro__)
```

Después, realiza lo siguiente:

38. Identifica las clases que aparecen en el resultado.
39. Comprueba si el orden coincide con el utilizado en la declaración de `VehiculoInteligente`.
40. Explica qué papel desempeña `object` en la cadena de herencia.
41. Explica por qué es importante utilizar `super()` cuando varias clases participan en la inicialización de un objeto.
## Parte G. Ampliación: Sobrescritura de métodos con `super()`

Añade un método llamado `mostrar_informacion()` a la clase `VehiculoInteligente`, sobrescribiendo el método heredado de `Vehiculo`.

El nuevo método debe:

42. Ejecutar primero el método original `mostrar_informacion()` de la clase base utilizando `super()`.
43. Mostrar después el identificador de la flota.
La salida esperada será:

```plain text
Matrícula: 1234-ABC
Modelo: Tesla Model 3
Identificador de flota: FLT-001
```

Comprueba qué sucede cuando ejecutas:

```python
vehiculo1.mostrar_informacion()
```

---

## Restricciones del ejercicio

- Debes utilizar al menos **cuatro clases base** y una clase hija con herencia múltiple.
- Todas las clases base deben definir atributos y métodos propios.
- Debes utilizar `super()` para inicializar los atributos mediante herencia múltiple cooperativa.
- Debes aplicar sobrescritura de métodos en la parte G.
- Debes comprobar el orden de resolución de métodos mediante `__mro__`.
- No debes utilizar librerías externas.
- No es necesario conectarse a vehículos reales ni implementar sistemas GPS o comunicaciones reales: todo el funcionamiento será simulado.
## Ejercicio P6: Refactorización de un sistema de incidencias informáticas

> 📖
## 📌 Enunciado

El departamento de informática de una empresa utiliza un programa para gestionar incidencias de sus empleados. Las incidencias pueden ser de **hardware**, **software** o **redes**, y cada tipo necesita una respuesta diferente.

El programa actual funciona, pero su estructura es especialmente difícil de mantener: guarda la información en **listas paralelas**, repite bloques enteros de instrucciones, mezcla la presentación con la lógica de negocio y utiliza condiciones anidadas innecesarias.

**Tu tarea consiste en refactorizarlo mediante Programación Orientada a Objetos (POO)**, aplicando herencia múltiple, polimorfismo y `super()`. El programa refactorizado debe producir la misma información que el original.

> **Importante:** No debes resolver el ejercicio creando únicamente una clase grande. Debes distribuir los atributos y métodos entre las clases indicadas.

## Parte A. Analizar el código original

**Archivo:** `incidencias.py`

```python
# Programa original: funciona, pero está muy mal organizado.
# NO debes corregirlo todavía: primero ejecútalo y analízalo.

numeros = [101, 102, 103, 104]
empleados = ["Ana", "Luis", "Marta", "Pedro"]
tipos = ["hardware", "software", "redes", "software"]
prioridades = ["alta", "media", "alta", "baja"]
descripciones = [
    "El ordenador no enciende",
    "La aplicación se bloquea",
    "No hay conexión a Internet",
    "No puedo actualizar el programa"
]

posicion = 0

while posicion < len(numeros):
    numero_actual = numeros[posicion]
    nombre_actual = empleados[posicion]
    problema_actual = descripciones[posicion]
    tipo_actual = tipos[posicion]
    prioridad_actual = prioridades[posicion]

    # Datos comunes, repetidos para cada tipo de incidencia.
    if tipo_actual == "hardware":
        print("-----------------------------")
        print("Incidencia:", numero_actual)
        print("Empleado:", nombre_actual)
        print("Descripción:", problema_actual)

        if prioridad_actual == "alta":
            texto_prioridad = "Prioridad: ALTA - atención urgente"
        else:
            if prioridad_actual == "media":
                texto_prioridad = "Prioridad: MEDIA - atención normal"
            else:
                texto_prioridad = "Prioridad: BAJA - atención no urgente"
        print(texto_prioridad)
        print("Solución: revisar componentes físicos")
        print("Incidencia registrada")

    else:
        if tipo_actual == "software":
            print("-----------------------------")
            print("Incidencia:", numero_actual)
            print("Empleado:", nombre_actual)
            print("Descripción:", problema_actual)

            # La misma lógica de prioridad vuelve a escribirse.
            if prioridad_actual == "alta":
                print("Prioridad: ALTA - atención urgente")
            elif prioridad_actual == "media":
                print("Prioridad: MEDIA - atención normal")
            else:
                print("Prioridad: BAJA - atención no urgente")

            print("Solución: comprobar y actualizar la aplicación")
            print("Incidencia registrada")

        else:
            if tipo_actual == "redes":
                print("-----------------------------")
                print("Incidencia:", numero_actual)
                print("Empleado:", nombre_actual)
                print("Descripción:", problema_actual)

                # Una tercera copia del mismo procesamiento.
                if prioridad_actual == "alta":
                    print("Prioridad: ALTA - atención urgente")
                elif prioridad_actual == "media":
                    print("Prioridad: MEDIA - atención normal")
                else:
                    print("Prioridad: BAJA - atención no urgente")

                print("Solución: verificar la conexión de red")
                print("Incidencia registrada")

    posicion = posicion + 1
```

Antes de modificarlo, **ejecuta el programa y verifica su salida**. Después, identifica: ¿qué instrucciones son comunes a todas las incidencias?, ¿qué bloques se han copiado tres veces?, ¿qué ocurre si las listas paralelas dejan de tener la misma longitud?, ¿qué instrucciones dependen de la prioridad? y ¿cuáles dependen del tipo de incidencia?

> **Importante:** No debes añadir nuevas funcionalidades ni cambiar los mensajes. El reto consiste en **conservar el comportamiento y mejorar la estructura**.

## Parte B. Crear dos clases base

Crea estas **dos clases independientes**:

| Clase | Atributos | Métodos |
| --- | --- | --- |
| `Incidencia` | `numero`, `empleado`, `descripcion` | `mostrar_informacion()`, `resolver()` |
| `GestionPrioridad` | `prioridad` | `mostrar_prioridad()` |

La clase `Incidencia` debe inicializar sus tres atributos. Su método `mostrar_informacion()` debe mostrar el número, el empleado y la descripción. El método `resolver()` debe mostrar inicialmente `Solución: revisión general de la incidencia`.

La clase `GestionPrioridad` debe inicializar `prioridad` y su método `mostrar_prioridad()` debe mostrar el mensaje correspondiente a `alta`, `media` o `baja`, tal como aparece en el programa original.

## Parte C. Aplicar herencia múltiple

Crea la clase `TicketSoporte`, que herede de ambas clases base:

```python
class TicketSoporte(Incidencia, GestionPrioridad):
    pass
```

Sustituye `pass` e implementa un constructor que permita inicializar los cuatro atributos heredados. Para mantener el ejercicio en un nivel básico, puedes llamar explícitamente a los constructores de las dos clases base:

```python
Incidencia.__init__(self, numero, empleado, descripcion)
GestionPrioridad.__init__(self, prioridad)
```

Añade un método `mostrar_detalles()` que ejecute `mostrar_informacion()` y `mostrar_prioridad()` para mostrar los datos comunes de cada ticket.

## Parte D. Crear tres clases especializadas

Crea las siguientes clases, todas hijas de `TicketSoporte`:

- `TicketHardware`
- `TicketSoftware`
- `TicketRedes`
Cada clase debe **sobrescribir** el método `resolver()` con el mensaje que le corresponda:

| Clase | Mensaje de `resolver()` |
| --- | --- |
| `TicketHardware` | `Solución: revisar componentes físicos` |
| `TicketSoftware` | `Solución: comprobar y actualizar la aplicación` |
| `TicketRedes` | `Solución: verificar la conexión de red` |

No repitas los atributos ni los métodos comunes en estas clases.

## Parte E. Reutilizar métodos con `super()`

En cada una de las tres clases especializadas, sobrescribe `mostrar_detalles()` para que:

44. Ejecute el método heredado `mostrar_detalles()` mediante `super()`.
45. Ejecute `self.resolver()`.
46. Muestre `Incidencia registrada`.
**Pista:** el comienzo del método será:

```python
def mostrar_detalles(self):
    super().mostrar_detalles()
    # Completa aquí las instrucciones restantes
```

En esta parte, `super()` se emplea para **reutilizar el método heredado**; no es necesario usarlo para coordinar los constructores de las dos clases base.

## Parte F. Aplicar polimorfismo

Crea una función llamada `atender_incidencia(ticket)` que reciba un objeto de cualquiera de las tres clases especializadas y ejecute:

```python
ticket.mostrar_detalles()
```

**Condición:** la función no debe utilizar `if`, `elif`, `type()` ni `isinstance()` para identificar la clase del ticket.

Crea cuatro objetos correspondientes a las cuatro incidencias del programa original, guárdalos en una lista y recórrela con un `for` para llamar a `atender_incidencia()`.

### Salida esperada

```plain text
Incidencia: 101
Empleado: Ana
Descripción: El ordenador no enciende
Prioridad: ALTA - atención urgente
Solución: revisar componentes físicos
Incidencia registrada
-----------------------------
Incidencia: 102
Empleado: Luis
Descripción: La aplicación se bloquea
Prioridad: MEDIA - atención normal
Solución: comprobar y actualizar la aplicación
Incidencia registrada
-----------------------------
Incidencia: 103
Empleado: Marta
Descripción: No hay conexión a Internet
Prioridad: ALTA - atención urgente
Solución: verificar la conexión de red
Incidencia registrada
-----------------------------
Incidencia: 104
Empleado: Pedro
Descripción: No puedo actualizar el programa
Prioridad: BAJA - atención no urgente
Solución: comprobar y actualizar la aplicación
Incidencia registrada
```

> Puedes mostrar la línea separadora antes de cada ticket, como en el código original. Lo importante es conservar los mensajes y el orden de la información.

## Parte G. Ampliación

La empresa empieza a recibir incidencias de **seguridad informática**.

Crea `TicketSeguridad` como nueva subclase de `TicketSoporte`. Debe sobrescribir `resolver()` para mostrar:

```plain text
Solución: comprobar accesos y cambiar credenciales
```

Crea un ticket de seguridad con estos datos:

- Número: `105`
- Empleado: `Sara`
- Descripción: `Se ha detectado un acceso sospechoso`
- Prioridad: `alta`
Añade el objeto a la lista y comprueba que puede atenderse **sin modificar ****`atender_incidencia()`**.

## Restricciones

- Utiliza **dos clases base**, una clase que aplique **herencia múltiple** y al menos **tres clases especializadas**.
- Utiliza atributos, constructores y métodos heredados.
- Aplica sobrescritura de métodos y `super()`.
- Aplica polimorfismo en la función que atiende los tickets.
- No utilices condiciones para distinguir clases de tickets durante su atención.
- No utilices librerías externas ni bases de datos.
- Simula la atención mediante mensajes `print()`; no es necesario resolver incidencias reales.

