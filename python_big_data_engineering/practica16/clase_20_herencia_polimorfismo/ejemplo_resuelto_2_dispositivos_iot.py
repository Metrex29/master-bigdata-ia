class Dispositivo:
    def ejecutar(self):
        print("4. Dispositivo: funcionamiento básico")


class Sensor(Dispositivo):
    def ejecutar(self):
        print("2. Sensor: obtener mediciones")
        super().ejecutar()


class Conectividad(Dispositivo):
    def ejecutar(self):
        print("3. Conectividad: enviar datos a la nube")
        super().ejecutar()


class SensorInteligente(Sensor, Conectividad):
    def ejecutar(self):
        print("1. SensorInteligente: iniciar operación")
        super().ejecutar()


# Crear objeto y ejecutar
sensor = SensorInteligente()
sensor.ejecutar()

# El MRO explica por qué super() en Sensor continúa con Conectividad
print(SensorInteligente.__mro__)
print()


# Ejercicio de comprobación: cambiando el orden de herencia
class SensorInteligente2(Conectividad, Sensor):
    def ejecutar(self):
        print("1. SensorInteligente: iniciar operación")
        super().ejecutar()


SensorInteligente2().ejecutar()
