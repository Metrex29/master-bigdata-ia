"""Ejercicio P4 - Polimorfismo en un sistema de procesamiento de datos
Herencia simple y polimorfismo, sin super(), sin herencia múltiple y sin if
para elegir el comportamiento de cada tipo de archivo."""

# ---------- Parte A: superclase ----------
class ArchivoDatos:
    def __init__(self, nombre, tamano):
        self.nombre = nombre
        self.tamano = tamano
    def mostrar_informacion(self):
        print("Nombre:", self.nombre)
        print("Tamaño:", self.tamano, "MB")
    def procesar(self):
        print("Procesamiento genérico de archivo")

# ---------- Parte B: subclases (heredan __init__ y mostrar_informacion) ----------
class ArchivoCSV(ArchivoDatos):
    def procesar(self):
        print("Procesando archivo CSV:", self.nombre)
        print("Leyendo registros separados por comas...")

class ArchivoJSON(ArchivoDatos):
    def procesar(self):
        print("Procesando archivo JSON:", self.nombre)
        print("Extrayendo propiedades de los objetos JSON...")

class ArchivoTXT(ArchivoDatos):
    def procesar(self):
        print("Procesando archivo TXT:", self.nombre)
        print("Leyendo líneas y realizando limpieza básica...")

# ---------- Parte C: objetos ----------
archivo1 = ArchivoCSV("ventas.csv", 15)
archivo2 = ArchivoJSON("sensores.json", 8)
archivo3 = ArchivoTXT("logs.txt", 25)

# ---------- Parte D: polimorfismo ----------
def ejecutar_procesamiento(archivo):
    # ni if ni isinstance: cada objeto sabe como procesarse
    archivo.mostrar_informacion()
    archivo.procesar()
    print()

# ---------- Parte E: varios archivos ----------
archivos = [archivo1, archivo2, archivo3]
for archivo in archivos:
    ejecutar_procesamiento(archivo)

# ---------- Parte F: ampliación con XML (sin tocar ejecutar_procesamiento) ----------
class ArchivoXML(ArchivoDatos):
    def procesar(self):
        print("Procesando archivo XML:", self.nombre)
        print("Analizando etiquetas y atributos XML...")

archivo4 = ArchivoXML("configuracion.xml", 2)
archivos.append(archivo4)
ejecutar_procesamiento(archivos[-1])

# ---------- Preguntas ----------
# 1. ¿Qué métodos heredan las clases hijas de ArchivoDatos?
#    Heredan __init__ (por eso se crean con nombre y tamano sin escribir otro
#    constructor), mostrar_informacion() y procesar(). procesar() lo heredan
#    pero lo sobrescriben.
#
# 2. ¿Por qué las subclases sobrescriben procesar()?
#    Porque cada formato se procesa de forma distinta. El procesar() de la
#    superclase es genérico y no sirve para ninguno en concreto.
#
# 3. ¿Dónde se aplica exactamente el polimorfismo?
#    En ejecutar_procesamiento(), en la línea archivo.procesar(): la misma
#    llamada ejecuta un método distinto según la clase del objeto que llega.
#
# 4. ¿Por qué no hace falta if o elif para identificar cada tipo?
#    Porque Python busca procesar() primero en la clase del objeto (y si no
#    está, en la superclase). La decisión la toma el propio objeto, no la
#    función.
#
# 5. ¿Qué ventaja da el polimorfismo al añadir ArchivoXML?
#    Que basta con crear la clase nueva: ejecutar_procesamiento() y el bucle
#    funcionan igual sin cambiar ni una línea. El código está abierto a
#    ampliarse sin modificar lo que ya funciona.
