class Mamifero:
    def __init__(self, sangre):
        self.sangre = sangre
    def tipo_sangre(self):
        print(self.sangre)

class Elefante(Mamifero):
    def __init__(self, sangre, sexo):
        self.sangre = sangre
        self.sexo = sexo
    def tipo_sangre(self):
        print('El tipo de sangre es', self.sangre)

j = Elefante('Frío', 'hembra')
print(repr(j.sexo))
