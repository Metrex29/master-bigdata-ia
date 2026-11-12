# Sin map: bucle for
numeros = [1, 2, 3, 4]
numeros_2 = []
for i in numeros:
    numeros_2.append(i * 2)
print(numeros)
print(numeros_2)

# Con map y lambda en una sola línea
numeros_3 = list(map(lambda i: i * 2, numeros))
print(numeros_3)

# El resultado se puede convertir a set o a tuple
numeros_3 = set(map(lambda i: i * 2, numeros))
print(numeros_3)
numeros_3 = tuple(map(lambda i: i * 2, numeros))
print(numeros_3)

# map con dos listas (se para en la más corta)
numeros_4 = [1, 2, 3, 4]
numeros_5 = [5, 6, 7]
print(numeros_4)
print(numeros_5)
print()
resultado = list(map(lambda x, y: x + y, numeros_4, numeros_5))
print(resultado)

# map con diccionarios: extraer los precios
items = [
    {'producto': 'camisa', 'precio': 100},
    {'producto': 'pantalones', 'precio': 300},
    {'producto': 'pantalones 2', 'precio': 200},
]

precios = list(map(lambda item: item['precio'], items))
print(precios)

# Lo mismo sin map ni lambda
def obtener_precios(lista_items):
    precios = []
    for item in lista_items:
        precios.append(item['precio'])
    return precios

precios = obtener_precios(items)
print(precios)

# Añadir un campo necesita varias líneas, así que se usa una función con def
# (ojo: esta función modifica los diccionarios originales)
def añadir_impuestos(item):
    item['impuestos'] = item['precio'] * .15
    return item

new_items = list(map(añadir_impuestos, items))
print(new_items)
