"""Ejercicio P5 - Sistema de vehículos inteligentes con herencia múltiple
VehiculoInteligente hereda de cuatro clases base y todos los constructores
son cooperativos: cada uno recoge sus atributos y pasa el resto con
super().__init__(**kwargs)."""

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
        # es la ultima del MRO antes de object: kwargs ya llega vacio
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
        # una sola llamada inicializa las cuatro clases base siguiendo el MRO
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
        # el de Vehiculo (sin la linea de flota, que ya se ha mostrado arriba)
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

# 1. Clases que aparecen: VehiculoInteligente, Vehiculo, SistemaGPS,
#    SistemaConectividad, SistemaDiagnostico y object.
# 2. Sí coincide con la declaración: primero la propia clase y después los
#    padres de izquierda a derecha, tal como se escribieron.
# 3. object es la clase base de todas las clases de Python y siempre va al
#    final del MRO. Su __init__ no recibe argumentos, por eso cuando la
#    cadena llega a él kwargs tiene que estar vacío (cada clase ya ha cogido
#    los suyos).
# 4. Con super() cada constructor llama al SIGUIENTE del MRO, no a su padre
#    directo, así se ejecutan los cuatro una sola vez y en orden. Si alguno
#    no llamara a super(), la cadena se cortaría y las clases siguientes no
#    inicializarían sus atributos (y daría AttributeError al usarlos).
#    Llamándolos a mano (Vehiculo.__init__(self, ...)) habría que repetir
#    todas las llamadas en la hija y se podrían ejecutar dos veces.

# ---------- Parte G: comprobación ----------
print()
vehiculo1.mostrar_informacion()
# Ahora se ejecuta el mostrar_informacion() de VehiculoInteligente, que
# primero llama con super() al de Vehiculo y luego añade la flota.
