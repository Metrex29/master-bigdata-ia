"""Ejercicio P2 - Refactorización de un sistema de dispositivos IoT
La clase original DispositivoIoT tenía atributos que no usaban todos los
sensores (profundidad, altitud...). Ahora la superclase solo guarda lo común y
cada sensor añade lo suyo, así no hace falta el if por tipo."""

class DispositivoIoT:
    def __init__(self, device_id, nombre, ubicacion, valor, unidad):
        self.device_id = device_id
        self.nombre = nombre
        self.ubicacion = ubicacion
        self.valor = valor
        self.unidad = unidad
    def mostrar_informacion(self):
        print("ID:", self.device_id)
        print("Nombre:", self.nombre)
        print("Ubicación:", self.ubicacion)
        print("Valor:", self.valor, self.unidad)

class SensorHumedad(DispositivoIoT):
    def __init__(self, device_id, nombre, ubicacion, valor, unidad, profundidad, calibracion):
        super().__init__(device_id, nombre, ubicacion, valor, unidad)
        self.profundidad = profundidad
        self.calibracion = calibracion
    def mostrar_informacion(self):
        super().mostrar_informacion()
        print("Profundidad:", self.profundidad, "cm")
        print("Calibración:", self.calibracion)

class SensorTemperatura(DispositivoIoT):
    def __init__(self, device_id, nombre, ubicacion, valor, unidad, altitud, precision):
        super().__init__(device_id, nombre, ubicacion, valor, unidad)
        self.altitud = altitud
        self.precision = precision
    def mostrar_informacion(self):
        super().mostrar_informacion()
        print("Altitud:", self.altitud, "m")
        print("Precisión:", self.precision, "°C")

class SensorViento(DispositivoIoT):
    def __init__(self, device_id, nombre, ubicacion, valor, unidad, orientacion, velocidad_maxima):
        super().__init__(device_id, nombre, ubicacion, valor, unidad)
        self.orientacion = orientacion
        self.velocidad_maxima = velocidad_maxima
    def mostrar_informacion(self):
        super().mostrar_informacion()
        print("Orientación:", self.orientacion)
        print("Velocidad máxima:", self.velocidad_maxima, "km/h")

class SensorTanque(DispositivoIoT):
    def __init__(self, device_id, nombre, ubicacion, valor, unidad, capacidad, nivel_bateria):
        super().__init__(device_id, nombre, ubicacion, valor, unidad)
        self.capacidad = capacidad
        self.nivel_bateria = nivel_bateria
    def mostrar_informacion(self):
        super().mostrar_informacion()
        print("Capacidad:", self.capacidad, "L")
        print("Nivel de batería:", self.nivel_bateria, "%")

dispositivos = [
    SensorHumedad("DEV001", "Sensor de suelo", "Parcela A", 45, "%", 30, "Automática"),
    SensorTemperatura("DEV002", "Sensor ambiental", "Parcela B", 26, "°C", 650, 0.5),
    SensorViento("DEV003", "Anemómetro", "Parcela C", 18, "km/h", "Norte", 80),
    SensorTanque("DEV004", "Tanque principal", "Parcela A", 75, "%", 5000, 90),
    SensorHumedad("DEV005", "Sensor de raíz", "Parcela C", 38, "%", 60, "Manual"),
    SensorTemperatura("DEV006", "Sensor de invernadero", "Invernadero 1", 31, "°C", 640, 0.2),
    SensorViento("DEV007", "Veleta norte", "Parcela B", 25, "km/h", "Noroeste", 95),
    SensorTanque("DEV008", "Tanque de riego", "Parcela B", 40, "%", 2000, 65),
]

for dispositivo in dispositivos:
    dispositivo.mostrar_informacion()
    # mensaje personalizado segun el tipo, con isinstance
    if isinstance(dispositivo, SensorHumedad):
        print("Categoría: Sensor de humedad")
    elif isinstance(dispositivo, SensorTemperatura):
        print("Categoría: Sensor de temperatura")
    elif isinstance(dispositivo, SensorViento):
        print("Categoría: Sensor de viento")
    elif isinstance(dispositivo, SensorTanque):
        print("Categoría: Sensor de tanque")
    print("-" * 40)
    print()

# Comprobacion con vars(): cada objeto solo tiene sus atributos, sin los None
# que tenia la clase original
print("=== Atributos de cada dispositivo (vars) ===")
for dispositivo in dispositivos[:4]:
    print(type(dispositivo).__name__, vars(dispositivo))
