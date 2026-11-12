# Ejercicio P5 - Sistema de vehículos inteligentes con herencia múltiple

# ---------- Parte A + C: clases base con super() cooperativo ----------
class Vehiculo:
    def __init__(self, matricula, modelo, **kwargs):
        self.matricula = matricula
        self.modelo = modelo
        super().__init__(**kwargs)
    def mostrar_informacion(self):
        print("Matrícula:", self.matricula)
        print("Modelo:", self.modelo)

class SistemaGPS:
    def __init__(self, latitud, longitud, **kwargs):
        self.latitud = latitud
        self.longitud = longitud
        super().__init__(**kwargs)
    def mostrar_ubicacion(self):
        print("Latitud:", self.latitud)
        print("Longitud:", self.longitud)

class SistemaConectividad:
    def __init__(self, direccion_ip, conectado, **kwargs):
        self.direccion_ip = direccion_ip
        self.conectado = conectado
        super().__init__(**kwargs)
    def mostrar_conexion(self):
        print("Dirección IP:", self.direccion_ip)
        if self.conectado:
            print("Estado: Conectado")
        else:
            print("Estado: Desconectado")

class SistemaDiagnostico:
    def __init__(self, nivel_bateria, temperatura_motor, **kwargs):
        self.nivel_bateria = nivel_bateria
        self.temperatura_motor = temperatura_motor
        super().__init__(**kwargs)
    def mostrar_diagnostico(self):
        print(f"Nivel de batería: {self.nivel_bateria}%")
        print(f"Temperatura del motor: {self.temperatura_motor} °C")

# ---------- Parte B: clase con herencia múltiple ----------
class VehiculoInteligente(
    Vehiculo,
    SistemaGPS,
    SistemaConectividad,
    SistemaDiagnostico
):
    def __init__(self, identificador_flota, **kwargs):
        # con una llamada se inicializan las 4 clases
        super().__init__(**kwargs)
        self.identificador_flota = identificador_flota

    # ---------- Parte G: sobrescritura con super() ----------
    def mostrar_informacion(self):
        super().mostrar_informacion()
        print("Identificador de flota:", self.identificador_flota)

    def mostrar_estado_completo(self):
        print("=" * 36)
        print("    ESTADO DEL VEHÍCULO INTELIGENTE")
        print("=" * 36)
        print()
        print("Identificador:", self.identificador_flota)
        print()
        print("--- INFORMACIÓN DEL VEHÍCULO ---")
        # el de Vehiculo, sin la linea de flota
        super().mostrar_informacion()
        print()
        print("--- SISTEMA GPS ---")
        self.mostrar_ubicacion()
        print()
        print("--- CONECTIVIDAD ---")
        self.mostrar_conexion()
        print()
        print("--- DIAGNÓSTICO ---")
        self.mostrar_diagnostico()

# ---------- Parte D: objetos ----------
vehiculo1 = VehiculoInteligente(
    identificador_flota="FLT-001", matricula="1234-ABC", modelo="Tesla Model 3",
    latitud=40.4168, longitud=-3.7038, direccion_ip="192.168.1.10", conectado=True,
    nivel_bateria=85, temperatura_motor=45,
)
vehiculo2 = VehiculoInteligente(
    identificador_flota="FLT-002", matricula="5678-DEF", modelo="Mercedes eSprinter",
    latitud=41.3874, longitud=2.1686, direccion_ip="192.168.1.11", conectado=False,
    nivel_bateria=42, temperatura_motor=65,
)

# ---------- Parte E: métodos heredados ----------
for vehiculo in [vehiculo1, vehiculo2]:
    vehiculo.mostrar_informacion()
    vehiculo.mostrar_ubicacion()
    vehiculo.mostrar_conexion()
    vehiculo.mostrar_diagnostico()
    print()
    vehiculo.mostrar_estado_completo()
    print()

# ---------- Parte F: MRO ----------
print(VehiculoInteligente.__mro__)
print([clase.__name__ for clase in VehiculoInteligente.__mro__])

# 1. Salen VehiculoInteligente, Vehiculo, SistemaGPS, SistemaConectividad,
#    SistemaDiagnostico y object.
# 2. Si, es el mismo orden en el que estan puestas en la declaracion.
# 3. object es la clase de la que heredan todas, siempre va la ultima. Su
#    __init__ no recibe nada, por eso kwargs tiene que llegar vacio.
# 4. Porque super() llama al siguiente del MRO y asi se ejecutan los cuatro
#    constructores una vez y en orden. Si uno no lo llama se corta la cadena y
#    los demas atributos no se crean.

# ---------- Parte G: comprobación ----------
print()
vehiculo1.mostrar_informacion()
# ahora usa el de VehiculoInteligente: primero el de Vehiculo y luego la flota
