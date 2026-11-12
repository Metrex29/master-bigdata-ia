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
