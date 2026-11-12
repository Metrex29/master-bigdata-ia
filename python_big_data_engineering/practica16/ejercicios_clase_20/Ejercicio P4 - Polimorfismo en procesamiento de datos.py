# Ejercicio P4 - Polimorfismo en un sistema de procesamiento de datos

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
# 1. Heredan __init__, mostrar_informacion() y procesar() (procesar lo sobrescriben).
# 2. Porque cada formato se procesa de una forma, el procesar() del padre es generico.
# 3. En ejecutar_procesamiento(), en archivo.procesar(): la misma llamada hace
#    una cosa distinta segun la clase del objeto.
# 4. Porque python busca procesar() primero en la clase del objeto, asi que es
#    el objeto el que decide, no la funcion.
# 5. Que solo hay que crear la clase nueva, la funcion y el bucle no se tocan.
