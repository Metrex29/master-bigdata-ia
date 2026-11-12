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
