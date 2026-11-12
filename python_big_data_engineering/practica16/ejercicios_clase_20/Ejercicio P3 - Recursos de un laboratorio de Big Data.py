"""Ejercicio P3 - Gestión de recursos de un laboratorio de Big Data
Superclase RecursoComputacional y tres subclases (Ordenador, Servidor y
DispositivoEdge). Se calcula el consumo de cada recurso y del laboratorio."""

class RecursoComputacional:
    TIPO = "Recurso"
    def __init__(self, id_recurso, nombre, fabricante, potencia_w, horas_uso):
        self.id_recurso = id_recurso
        self.nombre = nombre
        self.fabricante = fabricante
        self.potencia_w = potencia_w
        self.horas_uso = horas_uso
    def mostrar_informacion(self):
        print("Recurso:", self.id_recurso)
        # TIPO se busca primero en la subclase, asi cada una muestra el suyo
        print("Tipo:", self.TIPO)
        print("Nombre:", self.nombre)
        print("Fabricante:", self.fabricante)
    def calcular_consumo(self):
        # kWh = (W * horas) / 1000
        return (self.potencia_w * self.horas_uso) / 1000

class Ordenador(RecursoComputacional):
    TIPO = "Ordenador"
    def __init__(self, id_recurso, nombre, fabricante, potencia_w, horas_uso, procesador, ram_gb, sistema_operativo):
        super().__init__(id_recurso, nombre, fabricante, potencia_w, horas_uso)
        self.procesador = procesador
        self.ram_gb = ram_gb
        self.sistema_operativo = sistema_operativo
    def mostrar_informacion(self):
        super().mostrar_informacion()
        print("Procesador:", self.procesador)
        print("RAM:", self.ram_gb, "GB")
        print("Sistema operativo:", self.sistema_operativo)

class Servidor(RecursoComputacional):
    TIPO = "Servidor"
    def __init__(self, id_recurso, nombre, fabricante, potencia_w, horas_uso, num_cpu, ram_gb, almacenamiento_tb):
        super().__init__(id_recurso, nombre, fabricante, potencia_w, horas_uso)
        self.num_cpu = num_cpu
        self.ram_gb = ram_gb
        self.almacenamiento_tb = almacenamiento_tb
    def mostrar_informacion(self):
        super().mostrar_informacion()
        print("Número de CPU:", self.num_cpu)
        print("RAM:", self.ram_gb, "GB")
        print("Almacenamiento:", self.almacenamiento_tb, "TB")

class DispositivoEdge(RecursoComputacional):
    TIPO = "Dispositivo Edge"
    def __init__(self, id_recurso, nombre, fabricante, potencia_w, horas_uso, modelo_gpu, memoria_gpu_gb, tipo_inferencia):
        super().__init__(id_recurso, nombre, fabricante, potencia_w, horas_uso)
        self.modelo_gpu = modelo_gpu
        self.memoria_gpu_gb = memoria_gpu_gb
        self.tipo_inferencia = tipo_inferencia
    def mostrar_informacion(self):
        super().mostrar_informacion()
        print("GPU:", self.modelo_gpu)
        print("Memoria GPU:", self.memoria_gpu_gb, "GB")
        print("Inferencia:", self.tipo_inferencia)

recursos = [
    Ordenador("PC-01", "Puesto alumno 1", "Dell", 250, 50, "Intel Core i7", 32, "Windows 11"),
    Ordenador("PC-02", "Puesto alumno 2", "Lenovo", 200, 40, "AMD Ryzen 7", 16, "Ubuntu 24.04"),
    Servidor("SRV-01", "Nodo Spark 1", "HPE", 700, 60, 2, 128, 4),
    Servidor("SRV-02", "Nodo Kafka", "Dell", 500, 30, 1, 64, 2),
    DispositivoEdge("EDGE-01", "Cámara de aula", "NVIDIA", 60, 100, "Jetson AGX Orin", 32, "Visión artificial"),
    DispositivoEdge("EDGE-02", "Asistente de voz", "NVIDIA", 15, 120, "Jetson Orin Nano", 8, "Reconocimiento de voz"),
]

print("========== LABORATORIO BIG DATA ==========")
print()
consumo_total = 0
for recurso in recursos:
    recurso.mostrar_informacion()
    consumo = recurso.calcular_consumo()
    consumo_total += consumo
    print("Consumo acumulado:", round(consumo, 2), "kWh")
    print()

# contar cuantos hay de cada subclase con isinstance
ordenadores = 0
servidores = 0
edges = 0
for recurso in recursos:
    if isinstance(recurso, Ordenador):
        ordenadores += 1
    elif isinstance(recurso, Servidor):
        servidores += 1
    elif isinstance(recurso, DispositivoEdge):
        edges += 1

# el de mayor consumo
mayor = recursos[0]
for recurso in recursos:
    if recurso.calcular_consumo() > mayor.calcular_consumo():
        mayor = recurso

print("========== RESUMEN DEL LABORATORIO ==========")
print()
print("Ordenadores:", ordenadores)
print("Servidores:", servidores)
print("Dispositivos Edge:", edges)
print()
print("Consumo total:", round(consumo_total, 2), "kWh")
print("Dispositivo de mayor consumo:", mayor.id_recurso)
