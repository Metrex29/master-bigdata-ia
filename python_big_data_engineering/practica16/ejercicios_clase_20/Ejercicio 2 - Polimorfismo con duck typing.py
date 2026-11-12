"""Ejercicio 2 - Dos ejemplos de polimorfismo mediante duck typing
Duck typing: "si camina como un pato y hace cua, es un pato". A Python no le
importa la clase del objeto, solo que tenga el método que se va a llamar.
Por eso aquí las clases NO heredan de ninguna otra."""

# ---------- Ejemplo 1: exportar un informe a distintos formatos ----------

class ExportadorCSV:
    def exportar(self, filas):
        print("ventas.csv")
        print("producto,unidades")
        for producto, unidades in filas:
            print(f"{producto},{unidades}")

class ExportadorJSON:
    def exportar(self, filas):
        print("ventas.json")
        lista = []
        for producto, unidades in filas:
            lista.append({"producto": producto, "unidades": unidades})
        print(lista)

class ExportadorPantalla:
    def exportar(self, filas):
        print("Informe en pantalla")
        for producto, unidades in filas:
            print(f"  {producto:<10} {unidades:>4} uds")

def generar_informe(exportador, filas):
    # no se comprueba el tipo: basta con que tenga exportar()
    exportador.exportar(filas)
    print()

ventas = [("Portátil", 12), ("Monitor", 30), ("Teclado", 45)]
print("=== Ejemplo 1: exportadores ===")
for exportador in [ExportadorCSV(), ExportadorJSON(), ExportadorPantalla()]:
    generar_informe(exportador, ventas)

# ---------- Ejemplo 2: avisos de un pipeline por distintos canales ----------

class AvisoEmail:
    def __init__(self, destinatario):
        self.destinatario = destinatario
    def enviar(self, mensaje):
        print(f"[email a {self.destinatario}] {mensaje}")

class AvisoSlack:
    def __init__(self, canal):
        self.canal = canal
    def enviar(self, mensaje):
        print(f"[slack #{self.canal}] {mensaje}")

class AvisoLog:
    def enviar(self, mensaje):
        print(f"[log] ERROR - {mensaje}")

def avisar_fallo(canales, pipeline):
    for canal in canales:
        canal.enviar(f"El pipeline '{pipeline}' ha fallado")

print("=== Ejemplo 2: canales de aviso ===")
avisar_fallo([AvisoEmail("datos@empresa.com"), AvisoSlack("alertas"), AvisoLog()], "ventas_nocturno")
