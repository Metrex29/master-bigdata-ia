# Cubo de un número: con def y con lambda
def cubo(a):
    return a**3

b = cubo
print(b(8))

cubo = lambda a: a**3
b = cubo
print(b(8))

# Promedio de 3 números: con def y con lambda
def promedio(x, y, z):
    return (x + y + z) / 3

print(promedio(2, 4, 11))

promedio = lambda x, y, z: (x + y + z) / 3
print(promedio(2, 4, 11))

# Nombre completo: con def y con lambda
def nomb_comp(Nombre, Apellido):
    return f'El nombre completo es: {Nombre} {Apellido}'

x = nomb_comp
print(x('Nicolás', 'Pérez'))

nomb_comp = lambda Nombre, Apellido: f'El nombre completo es: {Nombre} {Apellido}'
t = nomb_comp('Nicolás', 'Pérez')
print(t)

# Lambda pasada directamente al print()
print((lambda x, y, z: (x + y + z) / 3)(2, 4, 11))
print((lambda a: a**3)(8))

# Lambda asignada a una variable
p = lambda a: a**3
print(p(8))

q = lambda x, y, z: (x + y + z) / 3
print(q(2, 4, 11))

# Lambda con contenedores (lista y tupla)
lista_1 = [1, 2, 3, 4, 5]
print((lambda L1: sum(L1) / len(L1))(lista_1))

tupla_2 = (1, 2, 3, 4, 5)
print((lambda t2: sum(t2) / len(t2))(tupla_2))
