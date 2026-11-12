# Ejercicio I5 - Depura el registro de equipos de proyecto

# 1. Por que la salida original esta mal:
# - Data Lake sale con Sara y Churn ML con Ana y Luis: miembros = [] esta en la
#   clase, asi que hay una sola lista para todos los equipos y el append mete
#   a todos en la misma. Las horas si salen bien porque self.horas es de cada uno.
# - "0 0" deberia ser "2 260": self.equipos_creados += 1 lee el 0 de la clase
#   pero al asignar con self crea un atributo nuevo en el objeto, y el de la
#   clase se queda en 0. Con horas_empresa pasa lo mismo.
# - "True": datos.miembros y ml.miembros son la misma lista (la de la clase).
#
# 2. Por que vars(datos) tiene equipos_creados y horas_empresa:
# vars() solo saca los atributos del objeto. Al hacer self.x += ... se crea un
# atributo en el objeto que tapa al de la clase, por eso salen ahi (con 1 y 200).
# miembros no sale porque append no asigna nada, solo cambia la lista de la clase.
#
# 3. Los tres errores:
# - miembros = [] en la clase   -> self.miembros = [] en el __init__
# - self.equipos_creados += 1   -> EquipoProyecto.equipos_creados += 1
# - self.horas_empresa += horas -> EquipoProyecto.horas_empresa += horas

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
