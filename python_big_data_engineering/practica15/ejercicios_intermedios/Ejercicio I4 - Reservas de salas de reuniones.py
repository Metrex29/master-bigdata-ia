"""Ejercicio I4 - Reservas de salas de reuniones
FranjaHoraria guarda las horas como minutos desde las 00:00 y Sala guarda sus
reservas como tuplas (franja, responsable, asistentes)."""

class FranjaHoraria:
    def __init__(self, inicio, fin):
        self.__inicio = self._a_minutos(inicio)
        self.__fin = self._a_minutos(fin)
    def _a_minutos(self, texto):
        horas, minutos = texto.split(":")
        return int(horas) * 60 + int(minutos)
    def __len__(self):
        return self.__fin - self.__inicio
    def __contains__(self, hora):
        # incluye el inicio y excluye el fin
        minutos = self._a_minutos(hora)
        return self.__inicio <= minutos < self.__fin
    def solapa(self, otra):
        # dentro de la clase si puedo usar los privados de otro objeto FranjaHoraria
        return self.__inicio < otra.__fin and otra.__inicio < self.__fin
    def __lt__(self, otra):
        return self.__inicio < otra.__inicio
    def __str__(self):
        ini = f"{self.__inicio // 60:02d}:{self.__inicio % 60:02d}"
        fin = f"{self.__fin // 60:02d}:{self.__fin % 60:02d}"
        return f"{ini}-{fin}"

class Sala:
    def __init__(self, nombre, capacidad):
        self.nombre = nombre
        self.capacidad = capacidad
        self.__reservas = []
    def reservar(self, inicio, fin, responsable, asistentes):
        franja = FranjaHoraria(inicio, fin)
        if asistentes > self.capacidad:
            return "RECHAZADA: aforo"
        for otra_franja, otro_responsable, otros_asistentes in self.__reservas:
            if franja.solapa(otra_franja):
                return f"RECHAZADA: solapa con {otra_franja} ({otro_responsable})"
        self.__reservas.append((franja, responsable, asistentes))
        return f"OK {franja}"
    def ocupada_a(self, hora):
        for franja, responsable, asistentes in self.__reservas:
            if hora in franja:
                return responsable
        return None
    def ocupacion(self, jornada_min=600):
        minutos = 0
        for franja, responsable, asistentes in self.__reservas:
            minutos += len(franja)
        return round(minutos / jornada_min * 100, 1)
    def agenda(self):
        lineas = []
        # sorted ordena las tuplas por su primer elemento, la franja (usa __lt__)
        for franja, responsable, asistentes in sorted(self.__reservas):
            lineas.append(f"{franja} · {responsable} ({asistentes} pers.)")
        return "\n".join(lineas)

sala = Sala("Atlas", 8)
print(sala.reservar("10:00", "11:30", "Ana", 6))
print(sala.reservar("09:00", "10:00", "Luis", 4))
print(sala.reservar("11:00", "12:00", "Marta", 5))
print(sala.reservar("12:00", "12:45", "Iker", 12))
print(sala.reservar("15:15", "16:00", "Iker", 7))
print(sala.agenda())
print(sala.ocupada_a("10:59"), sala.ocupada_a("11:30"), sala.ocupada_a("15:15"))
print("Ocupación:", sala.ocupacion(), "%")
f = FranjaHoraria("08:45", "09:20")
print(f, len(f), "09:20" in f)
