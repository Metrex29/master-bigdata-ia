# Ejercicio P6 - Refactorización de un sistema de incidencias informáticas

# ---------- Parte A: analisis del original ----------
# - Comun a todas: separador, numero, empleado, descripcion, prioridad e
#   "Incidencia registrada".
# - Se repite 3 veces el bloque de datos y el de la prioridad.
# - Si las listas no miden lo mismo: si alguna es mas corta da IndexError y
#   si es mas larga lo que sobra no se usa.
# - De la prioridad depende el texto ALTA / MEDIA / BAJA y del tipo solo la
#   linea de Solucion.

# ---------- Parte B: dos clases base ----------
class Incidencia:
    def __init__(self, numero, empleado, descripcion):
        self.numero = numero
        self.empleado = empleado
        self.descripcion = descripcion
    def mostrar_informacion(self):
        print("Incidencia:", self.numero)
        print("Empleado:", self.empleado)
        print("Descripción:", self.descripcion)
    def resolver(self):
        print("Solución: revisión general de la incidencia")

class GestionPrioridad:
    # un diccionario en vez de ifs anidados
    MENSAJES = {
        "alta": "Prioridad: ALTA - atención urgente",
        "media": "Prioridad: MEDIA - atención normal",
        "baja": "Prioridad: BAJA - atención no urgente",
    }
    def __init__(self, prioridad):
        self.prioridad = prioridad
    def mostrar_prioridad(self):
        print(GestionPrioridad.MENSAJES[self.prioridad])

# ---------- Parte C: herencia múltiple ----------
class TicketSoporte(Incidencia, GestionPrioridad):
    def __init__(self, numero, empleado, descripcion, prioridad):
        Incidencia.__init__(self, numero, empleado, descripcion)
        GestionPrioridad.__init__(self, prioridad)
    def mostrar_detalles(self):
        self.mostrar_informacion()
        self.mostrar_prioridad()

# ---------- Parte D + E: clases especializadas ----------
class TicketHardware(TicketSoporte):
    def resolver(self):
        print("Solución: revisar componentes físicos")
    def mostrar_detalles(self):
        super().mostrar_detalles()
        self.resolver()
        print("Incidencia registrada")

class TicketSoftware(TicketSoporte):
    def resolver(self):
        print("Solución: comprobar y actualizar la aplicación")
    def mostrar_detalles(self):
        super().mostrar_detalles()
        self.resolver()
        print("Incidencia registrada")

class TicketRedes(TicketSoporte):
    def resolver(self):
        print("Solución: verificar la conexión de red")
    def mostrar_detalles(self):
        super().mostrar_detalles()
        self.resolver()
        print("Incidencia registrada")

# ---------- Parte F: polimorfismo ----------
def atender_incidencia(ticket):
    # sin if ni isinstance: cada ticket sabe resolverse
    ticket.mostrar_detalles()

tickets = [
    TicketHardware(101, "Ana", "El ordenador no enciende", "alta"),
    TicketSoftware(102, "Luis", "La aplicación se bloquea", "media"),
    TicketRedes(103, "Marta", "No hay conexión a Internet", "alta"),
    TicketSoftware(104, "Pedro", "No puedo actualizar el programa", "baja"),
]

# ---------- Parte G: ampliación con seguridad ----------
class TicketSeguridad(TicketSoporte):
    def resolver(self):
        print("Solución: comprobar accesos y cambiar credenciales")
    def mostrar_detalles(self):
        super().mostrar_detalles()
        self.resolver()
        print("Incidencia registrada")

tickets.append(TicketSeguridad(105, "Sara", "Se ha detectado un acceso sospechoso", "alta"))

# separador antes de cada ticket, igual que el programa original
for ticket in tickets:
    print("-----------------------------")
    atender_incidencia(ticket)
