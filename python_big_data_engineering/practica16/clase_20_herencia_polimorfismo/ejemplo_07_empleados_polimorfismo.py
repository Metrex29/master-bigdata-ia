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
