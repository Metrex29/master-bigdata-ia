class Climatizador:
    TEMP_MIN = 18
    TEMP_MAX = 27
    def __init__(self,sala, consigna_inicial): 
        self.sala = sala
        # atributo privado: desde fuera solo se lee con el metodo consigna()
        self.__consigna = self._limitar(consigna_inicial)
        # Crea una lista y guarda la primera temperatura como punto de partida
        self._historial = [self.__consigna]
    def _limitar(self, valor):
        if valor > Climatizador.TEMP_MAX:
            return Climatizador.TEMP_MAX
        elif valor < Climatizador.TEMP_MIN:
            return Climatizador.TEMP_MIN
        else :
            return valor
    def ajustar(self, grados):
        temp = self.__consigna + grados
        self.__consigna = self._limitar(temp)
        # append no devuelve nada (None), por eso se devuelve la consigna aparte
        self._historial.append(self.__consigna)
        return self.__consigna
    def consigna(self):
        return self.__consigna
    def __str__(self):
        cambios = len(self._historial) -1
        return f"Sala {self.sala} · {self.__consigna} °C · {cambios} cambios"

sala_a = Climatizador("A", 22)
sala_b = Climatizador("B", 31)
print(sala_a.ajustar(-3), sala_a.ajustar(-4), sala_a.ajustar(6))
print(sala_a)
print(sala_b)
print(sala_a._historial)
print(vars(sala_b))
print(hasattr(sala_a, "__consigna"), hasattr(sala_a, "_Climatizador__consigna"))

# ¿Por qué hasattr(sala_a, "__consigna") devuelve False si el atributo existe?
# Por el name mangling: cuando un atributo empieza por dos guiones bajos dentro
# de una clase, Python le cambia el nombre a _NombreClase__atributo. Por eso en
# el objeto no existe "__consigna" sino "_Climatizador__consigna" (se ve en
# vars(sala_b)), y hasattr con el nombre original no lo encuentra.
