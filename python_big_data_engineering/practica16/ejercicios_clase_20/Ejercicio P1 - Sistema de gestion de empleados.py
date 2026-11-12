"""Ejercicio P1 - Sistema de gestión de empleados
Superclase Empleado y tres subclases (Desarrollador, AnalistaDatos y
AdministradorSistemas) que sobrescriben mostrar_informacion()."""

class Empleado:
    def __init__(self, id_empleado, nombre, salario_base, departamento):
        self.id_empleado = id_empleado
        self.nombre = nombre
        self.salario_base = salario_base
        self.departamento = departamento
    def mostrar_informacion(self):
        print("ID:", self.id_empleado)
        print("Nombre:", self.nombre)
        print("Departamento:", self.departamento)
        print("Salario base:", self.salario_base, "€")

class Desarrollador(Empleado):
    def __init__(self, id_empleado, nombre, salario_base, departamento, lenguaje_principal, nivel):
        super().__init__(id_empleado, nombre, salario_base, departamento)
        self.lenguaje_principal = lenguaje_principal
        self.nivel = nivel
    def mostrar_informacion(self):
        # primero lo comun (de la superclase) y luego lo propio
        super().mostrar_informacion()
        print("Lenguaje principal:", self.lenguaje_principal)
        print("Nivel:", self.nivel)

class AnalistaDatos(Empleado):
    def __init__(self, id_empleado, nombre, salario_base, departamento, herramienta_bi, especialidad):
        super().__init__(id_empleado, nombre, salario_base, departamento)
        self.herramienta_bi = herramienta_bi
        self.especialidad = especialidad
    def mostrar_informacion(self):
        super().mostrar_informacion()
        print("Herramienta BI:", self.herramienta_bi)
        print("Especialidad:", self.especialidad)

class AdministradorSistemas(Empleado):
    def __init__(self, id_empleado, nombre, salario_base, departamento, sistema_operativo, certificacion):
        super().__init__(id_empleado, nombre, salario_base, departamento)
        self.sistema_operativo = sistema_operativo
        self.certificacion = certificacion
    def mostrar_informacion(self):
        super().mostrar_informacion()
        print("Sistema operativo:", self.sistema_operativo)
        print("Certificación:", self.certificacion)

empleados = [
    Desarrollador("E001", "Ana López", 2800, "Desarrollo", "Python", "Senior"),
    AnalistaDatos("E002", "Carlos Pérez", 2600, "Datos", "Power BI", "Análisis de ventas"),
    AdministradorSistemas("E003", "Laura Gómez", 2900, "Infraestructura", "Linux", "AZ-104"),
    Desarrollador("E004", "Javier Ruiz", 2200, "Desarrollo", "Java", "Junior"),
    AnalistaDatos("E005", "Marta Sanz", 2700, "Datos", "Tableau", "Previsión de demanda"),
    AdministradorSistemas("E006", "Diego Navarro", 2750, "Infraestructura", "Windows Server", "AZ-800"),
]

for empleado in empleados:
    empleado.mostrar_informacion()
    print()
