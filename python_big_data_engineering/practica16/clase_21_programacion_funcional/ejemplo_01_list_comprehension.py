import random

# Generar 20 números aleatorios en el rango de 10 a 100
a = [random.randint(10, 100) for n in range(20)]
print(a)

# Generar cuadrado y cubo de todos los números entre 0 y 10
a = [(x, x**2, x**3) for x in range(10)]
print(a)

# Convertir una lista de strings a una lista de enteros
a = [int(x) for x in ['10', '20', '30', '40']]
print(a)

# --- if en list comprehension ---
# Generar una lista de números pares en el rango de 10 a 30
a = [n for n in range(10, 30) if n % 2 == 0]
print(a)

# De una lista, eliminar todos los números con valor entre 20 y 50
a = [num for num in a if num < 20 or num > 50]
print(a)

# --- if-else en list comprehension (va antes del for) ---
# Reemplazar una vocal en una cadena con !
a = ['!' if alphabet in 'aeiou' else alphabet for alphabet in 'Technical']
print(a)

# --- varios for ---
# Aplanar una lista de listas
arr = [[1, 2, 3, 4], [5, 6, 7, 8], [10, 11, 12, 13]]
b = [n for ele in arr for n in ele]  # una forma
print(b)
c = [*arr[0], *arr[1], *arr[2]]  # otra forma, desempaquetando con *
print(c)

# for anidado en una comprehension vs comprehension anidada
lst = [a + b for a in [1, 2, 3] for b in [3, 4, 5]]
print(lst)
lst = [[a + b for a in [1, 2, 3]] for b in [3, 4, 5]]
print(lst)

# Generar todas las combinaciones únicas de 1, 2 y 3
a = [(i, j, k) for i in [1, 2, 3] for j in [1, 2, 3] for k in [1, 2, 3] if i != j and j != k and k != i]
print(a)
