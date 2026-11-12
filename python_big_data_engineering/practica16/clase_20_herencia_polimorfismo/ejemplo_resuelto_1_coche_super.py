# ---------- Con super(): Python recorre el MRO ----------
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


coche = Coche()
coche.iniciar()
print()


# ---------- Mismo ejemplo sin super(): llamadas explícitas ----------
class Vehiculo2:
    def iniciar(self):
        print("Vehículo preparado")


class Motor2(Vehiculo2):
    def iniciar(self):
        print("Motor arrancado")


class Luces2(Vehiculo2):
    def iniciar(self):
        print("Luces encendidas")


class Coche2(Motor2, Luces2):
    def iniciar(self):
        print("Iniciando coche")

        Motor2.iniciar(self)
        Luces2.iniciar(self)
        Vehiculo2.iniciar(self)


coche2 = Coche2()
coche2.iniciar()
