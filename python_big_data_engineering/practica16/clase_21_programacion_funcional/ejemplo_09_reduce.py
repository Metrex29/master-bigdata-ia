import functools

# reduce con lambda: suma acumulada
numbers = [1, 2, 3, 4]
result = functools.reduce(lambda counter, item: counter + item, numbers)
print(result)

# Lo mismo sin funciones de orden superior
def sumar_lista(lista):
    total = 0
    for numero in lista:
        total += numero
    return total

result = sumar_lista(numbers)
print(result)

# reduce con diccionarios y valor inicial 0: precio total
items = [
    {'producto': 'camisa', 'precio': 100},
    {'producto': 'pantalones', 'precio': 300},
    {'producto': 'pantalones 2', 'precio': 200},
]

def accum(counter, item):
    print('counter => ', counter)
    print('item => ', item)
    return counter + item['precio']

total = functools.reduce(accum, items, 0)
print(total)
