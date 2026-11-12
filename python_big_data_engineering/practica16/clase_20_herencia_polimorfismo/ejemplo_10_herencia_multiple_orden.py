# En herencia múltiple Python da prioridad a la clase más a la izquierda
class A:
    def __init__(self):
        print("Soy de clase A")
    def a(self):
        print("Este método lo heredo de A")

class B:
    def __init__(self):
        print("Soy de clase B")
    def b(self):
        print("Este método lo heredo de B")

# C(A, B): se usa el __init__ de A
class C1(A, B):
    pass

c1 = C1()

# C(B, A): se usa el __init__ de B, pero se heredan los métodos de las dos
class C(B, A):
    def c(self):
        print("Este método es de C")

c = C()
c.a()
c.b()
c.c()
