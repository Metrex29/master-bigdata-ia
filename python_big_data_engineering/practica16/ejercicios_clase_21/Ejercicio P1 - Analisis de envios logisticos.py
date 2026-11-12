"""Ejercicio propuesto P1 - Sistema de análisis de envíos logísticos
Combina herencia y polimorfismo (calcular_coste), comprehensions (lista, set y
diccionario) y programación funcional (funciones como argumento y funciones que
devuelven funciones)."""

# ---------- Parte A: jerarquía de clases ----------
class Envio:
    def __init__(self, envio_id, destino, peso):
        self.envio_id = envio_id
        self.destino = destino
        self.peso = peso
    def calcular_coste(self):
        # tarifa base; float para que salga 7.0 y no 7
        return float(self.peso * 2)
    def mostrar_informacion(self):
        return f"{self.envio_id} · {self.destino} · {self.peso} kg"

class EnvioNacional(Envio):
    def calcular_coste(self):
        return super().calcular_coste() + 3

class EnvioInternacional(Envio):
    def calcular_coste(self):
        return super().calcular_coste() + 15

class EnvioUrgente(Envio):
    def calcular_coste(self):
        return super().calcular_coste() * 1.5

# ---------- Parte B: objetos y polimorfismo ----------
envios = [
    EnvioNacional("E01", "Madrid", 2),
    EnvioInternacional("E02", "París", 3),
    EnvioUrgente("E03", "Sevilla", 4),
    EnvioNacional("E04", "Valencia", 5),
    EnvioInternacional("E05", "Roma", 1),
    EnvioUrgente("E06", "Bilbao", 2),
    EnvioNacional("E07", "Málaga", 1),
]

# ¿Por qué envio.calcular_coste() ejecuta una versión distinta según el objeto?
# Porque Python busca el método en la clase del objeto antes que en la
# superclase. Cada subclase sobrescribe calcular_coste(), así que para un
# EnvioUrgente se ejecuta el de EnvioUrgente, para un EnvioNacional el suyo,
# etc. La llamada es la misma, pero el objeto decide qué código se ejecuta
# (polimorfismo). Con super() cada una reutiliza el cálculo base peso * 2.

# ---------- Parte C: comprehensions ----------
envios_caros = [envio.envio_id for envio in envios if envio.calcular_coste() >= 12]
tipos_envio = {type(envio).__name__ for envio in envios}
costes_por_envio = {envio.envio_id: envio.calcular_coste() for envio in envios}

# ---------- Parte D: programación funcional ----------
def aplicar_operacion(funcion, valor):
    return funcion(valor)

def redondear_euros(importe):
    return round(importe, 2)

def crear_descuento(porcentaje):
    # la funcion interna "recuerda" el porcentaje (closure)
    def aplicar_descuento(importe):
        return importe * (1 - porcentaje / 100)
    return aplicar_descuento

descontar_10 = crear_descuento(10)

costes_con_descuento = {
    envio_id: aplicar_operacion(redondear_euros, aplicar_operacion(descontar_10, coste))
    for envio_id, coste in costes_por_envio.items()
    if coste >= 12
}

# ---------- Parte E: informe ----------
for envio in envios:
    print(f"{envio.envio_id}: {envio.calcular_coste()} €")
print()
print("Envíos caros:", envios_caros)
print()
print("Tipos de envío:", sorted(tipos_envio))
print()
print("Costes por envío:", costes_por_envio)
print()
print("Costes con descuento:", costes_con_descuento)

# comprobaciones de la parte D
print()
print(aplicar_operacion(redondear_euros, 12.345))
print(descontar_10(100))
