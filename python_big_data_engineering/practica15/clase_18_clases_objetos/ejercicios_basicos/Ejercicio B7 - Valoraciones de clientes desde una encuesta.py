class Valoracion:
    def __init__(self, texto):
        # "4,5/5" -> "4,5" -> "4.5" -> 4.5
        antes = texto.split("/")[0]
        self.__nota = float(antes.replace(",", "."))
    def __float__(self):
        return self.__nota
    def __int__(self):
        # ojo: round(4.5) da 4 (redondea al par)
        return round(self.__nota)
    def __bool__(self):
        return self.__nota != 0
    def __str__(self):
        llenas = int(self)
        return "★" * llenas + "☆" * (5 - llenas) + f" ({self.__nota})"

respuestas = ["4,5/5", "3/5", "0/5", "2,4/5", "5/5", "0/5"]
valoraciones = [Valoracion(r) for r in respuestas]
for v in valoraciones:
    print(str(v), float(v), int(v), bool(v))
validas = [v for v in valoraciones if v]
print("Respuestas válidas:", len(validas), "de", len(valoraciones))
print("Media:", round(sum([float(v) for v in validas]) / len(validas), 2))
