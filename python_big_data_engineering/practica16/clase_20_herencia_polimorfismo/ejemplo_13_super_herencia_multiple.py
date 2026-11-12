class A:
    def accion(self):
        print("Acción en A")

class B(A):
    def accion(self):
        print("Acción en B")
        super().accion()

class C(A):
    def accion(self):
        print("Acción en C")
        super().accion()

class D(B, C):
    def accion(self):
        print("Acción en D")
        super().accion()

d = D()
d.accion()
