# Una función de orden superior recibe otras funciones como argumentos o las devuelve
def incrementar(x):
    return x + 1

def func_orden_sup(x, func):
    return x + func(x)

resultado = func_orden_sup(2, incrementar)
# 2 + (2 + 1)
print(resultado)

# Lo mismo con lambda
incrementar = lambda x: x + 1
func_orden_sup = lambda x, func: x + func(x)

resultado = func_orden_sup(2, incrementar)
print(resultado)

# Lambda como key de sorted() para ordenar un diccionario por valores
d = {'Aceite': 230, 'Pan': 150, 'Salmón': 175, 'Jamón': 35}
d1 = sorted(d.items(), key=lambda a: a[1])
print(d1)
