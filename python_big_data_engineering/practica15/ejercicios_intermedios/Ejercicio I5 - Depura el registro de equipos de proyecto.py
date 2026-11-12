"""Ejercicio I5 - Depura el registro de equipos de proyecto

1. Por qué cada línea de la salida original es incorrecta:

   - "Data Lake: ['Ana', 'Luis', 'Sara'] · 200 h"
     Sara no es de Data Lake. `miembros = []` es un atributo DE CLASE, así que
     solo hay una lista y la comparten todos los equipos. `self.miembros.append`
     no crea nada nuevo: modifica esa lista común. Las horas (200) sí están bien
     porque `self.horas = 0` se crea en el __init__ y es de cada equipo.

   - "Churn ML: ['Ana', 'Luis', 'Sara'] · 60 h"
     Mismo problema: Ana y Luis aparecen en Churn ML porque es la misma lista.

   - "0 0"
     Debería ser "2 260". `self.equipos_creados += 1` es lo mismo que
     `self.equipos_creados = self.equipos_creados + 1`: lee el 0 de la clase,
     pero al ASIGNAR con self crea un atributo nuevo en el objeto. La clase
     nunca cambia y se queda en 0. Con `self.horas_empresa += horas` pasa igual.

   - "True"
     `datos.miembros is ml.miembros` da True porque los dos nombres apuntan al
     mismo objeto lista, el de la clase. Cada equipo debería tener la suya.

2. Por qué vars(datos) contiene equipos_creados y horas_empresa:
   vars() solo enseña los atributos del propio objeto (su __dict__). Al hacer
   `self.x += ...` Python asigna sobre el objeto, y eso crea un atributo de
   instancia con el mismo nombre que "tapa" al de la clase. Por eso salen en
   vars(datos) con los valores 1 y 200, mientras que en la clase siguen a 0.
   En cambio miembros no sale, porque append no asigna: solo modifica la lista
   de la clase.

3. Los tres errores y su corrección:
   - `miembros = []` en la clase      -> `self.miembros = []` en el __init__
   - `self.equipos_creados += 1`      -> `EquipoProyecto.equipos_creados += 1`
   - `self.horas_empresa += horas`    -> `EquipoProyecto.horas_empresa += horas`
"""

class EquipoProyecto:
    horas_empresa = 0
    equipos_creados = 0
    def __init__(self, nombre):
        self.nombre = nombre
        self.horas = 0
        # lista propia de cada equipo
        self.miembros = []
        EquipoProyecto.equipos_creados += 1
    def incorporar(self, persona, horas):
        self.miembros.append(persona)
        self.horas += horas
        EquipoProyecto.horas_empresa += horas
    def __str__(self):
        return f"{self.nombre}: {self.miembros} · {self.horas} h"

datos = EquipoProyecto("Data Lake")
ml = EquipoProyecto("Churn ML")
datos.incorporar("Ana", 120)
datos.incorporar("Luis", 80)
ml.incorporar("Sara", 60)
print(datos)
print(ml)
print(EquipoProyecto.equipos_creados, EquipoProyecto.horas_empresa)
print(datos.miembros is ml.miembros)
print(vars(datos))
