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
