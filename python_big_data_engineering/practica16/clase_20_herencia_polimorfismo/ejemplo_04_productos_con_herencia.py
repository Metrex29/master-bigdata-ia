# Superclase con los atributos comunes
class Producto:
    def __init__(self, referencia, nombre, pvp, descripcion):
        self.referencia = referencia
        self.nombre = nombre
        self.pvp = pvp
        self.descripcion = descripcion

    def __str__(self):
        return f"REFERENCIA\t {self.referencia}\n" \
               f"NOMBRE\t\t {self.nombre}\n" \
               f"PVP\t\t {self.pvp}\n" \
               f"DESCRIPCIÓN\t {self.descripcion}\n"

# Subclase sin nada propio: usa todo lo de la superclase
class Adorno(Producto):
    pass

# Subclases con atributos adicionales
class Alimento(Producto):
    productor = ""
    distribuidor = ""

    def __str__(self):
        return f"REFERENCIA\t {self.referencia}\n" \
               f"NOMBRE\t\t {self.nombre}\n" \
               f"PVP\t\t {self.pvp}\n" \
               f"DESCRIPCIÓN\t {self.descripcion}\n" \
               f"PRODUCTOR\t {self.productor}\n" \
               f"DISTRIBUIDOR\t {self.distribuidor}\n"

class Libro(Producto):
    isbn = ""
    autor = ""

    def __str__(self):
        return f"REFERENCIA\t {self.referencia}\n" \
               f"NOMBRE\t\t {self.nombre}\n" \
               f"PVP\t\t {self.pvp}\n" \
               f"DESCRIPCIÓN\t {self.descripcion}\n" \
               f"ISBN\t\t {self.isbn}\n" \
               f"AUTOR\t\t {self.autor}\n"

adorno = Adorno(2034, "Vaso adornado", 15, "Vaso de porcelana")
print(adorno)

# Usar las subclases
alimento = Alimento(2035, "Botella de Aceite de Oliva", 5, "250 ML")
alimento.productor = "La Aceitera"
alimento.distribuidor = "Distribuciones SA"
print(alimento)

libro = Libro(2036, "Cocina Mediterránea", 9, "Recetas sanas y buenas")
libro.isbn = "0-123456-78-9"
libro.autor = "Doña Juana"
print(libro)

# Trabajando en conjunto
productos = [adorno, alimento]
productos.append(libro)
print(productos)

for producto in productos:
    print(producto, "\n")

for producto in productos:
    print(producto.referencia, producto.nombre)

# Si un objeto no tiene el atributo da error:
#   for producto in productos:
#       print(producto.autor)  -> AttributeError: 'Adorno' object has no attribute 'autor'
# Con isinstance() se elige qué atributos mostrar según la clase:
for producto in productos:
    if isinstance(producto, Adorno):
        print(producto.referencia, producto.nombre)
    elif isinstance(producto, Alimento):
        print(producto.referencia, producto.nombre, producto.productor)
    elif isinstance(producto, Libro):
        print(producto.referencia, producto.nombre, producto.isbn)
