def saludar():
    print("¡Hola!")

# Asignamos la función a una variable (sin paréntesis) y la llamamos con ella
mi_funcion = saludar
mi_funcion()


# Las funciones pueden pasarse como argumentos
def aplicar(funcion, valor):
    return funcion(valor)

def cuadrado(x):
    return x * x

resultado = aplicar(cuadrado, 5)
print(resultado)


# Función que devuelve otra función
def crear_multiplicador(n):
    def multiplicar(x):
        return x * n
    return multiplicar

duplicar = crear_multiplicador(2)
print(duplicar(10))

triplicar = crear_multiplicador(3)
print(triplicar(30))


# Funciones construidas en tiempo de ejecución
def construir_funcion_operacion(operador):
    def sumar(x, y):
        return x + y

    def restar(x, y):
        return x - y

    if operador == 'sumar':
        return sumar
    elif operador == 'restar':
        return restar
    else:
        raise ValueError("Operador no soportado")

operacion = construir_funcion_operacion('restar')
print(operacion(10, 4))

otra_operacion = construir_funcion_operacion('sumar')
print(otra_operacion(3, 7))
