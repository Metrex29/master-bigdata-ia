"""Ejercicio 1 - Superclase Vehiculo
Superclase Vehiculo con los atributos comunes y cuatro subclases (Coche, Moto,
Camion y Autobus) con sus atributos adicionales. Se crea un objeto de cada una."""

class Vehiculo:
    def __init__(self, matricula, marca, modelo, anio, color):
        self.matricula = matricula
        self.marca = marca
        self.modelo = modelo
        self.anio = anio
        self.color = color
    def mostrar_informacion(self):
        print("Matrícula:", self.matricula)
        print("Vehículo:", self.marca, self.modelo, f"({self.anio})")
        print("Color:", self.color)

class Coche(Vehiculo):
    def __init__(self, matricula, marca, modelo, anio, color, num_puertas, combustible):
        # los atributos comunes los guarda la superclase
        super().__init__(matricula, marca, modelo, anio, color)
        self.num_puertas = num_puertas
        self.combustible = combustible
    def mostrar_informacion(self):
        print("--- Coche ---")
        super().mostrar_informacion()
        print("Puertas:", self.num_puertas)
        print("Combustible:", self.combustible)

class Moto(Vehiculo):
    def __init__(self, matricula, marca, modelo, anio, color, cilindrada, tipo):
        super().__init__(matricula, marca, modelo, anio, color)
        self.cilindrada = cilindrada
        self.tipo = tipo
    def mostrar_informacion(self):
        print("--- Moto ---")
        super().mostrar_informacion()
        print("Cilindrada:", self.cilindrada, "cc")
        print("Tipo:", self.tipo)

class Camion(Vehiculo):
    def __init__(self, matricula, marca, modelo, anio, color, carga_max_t, num_ejes):
        super().__init__(matricula, marca, modelo, anio, color)
        self.carga_max_t = carga_max_t
        self.num_ejes = num_ejes
    def mostrar_informacion(self):
        print("--- Camión ---")
        super().mostrar_informacion()
        print("Carga máxima:", self.carga_max_t, "t")
        print("Ejes:", self.num_ejes)

class Autobus(Vehiculo):
    def __init__(self, matricula, marca, modelo, anio, color, plazas, linea):
        super().__init__(matricula, marca, modelo, anio, color)
        self.plazas = plazas
        self.linea = linea
    def mostrar_informacion(self):
        print("--- Autobús ---")
        super().mostrar_informacion()
        print("Plazas:", self.plazas)
        print("Línea:", self.linea)

coche = Coche("1234 KLM", "Seat", "León", 2022, "Blanco", 5, "Gasolina")
moto = Moto("5678 HJK", "Yamaha", "MT-07", 2021, "Azul", 689, "Naked")
camion = Camion("9012 BCD", "Volvo", "FH16", 2019, "Rojo", 40, 3)
autobus = Autobus("3456 FGH", "Mercedes", "Citaro", 2020, "Verde", 90, "L5 Centro - Aeropuerto")

vehiculos = [coche, moto, camion, autobus]
for vehiculo in vehiculos:
    vehiculo.mostrar_informacion()
    print()
