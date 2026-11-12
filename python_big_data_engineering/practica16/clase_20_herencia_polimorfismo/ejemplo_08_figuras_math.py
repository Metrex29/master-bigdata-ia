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
