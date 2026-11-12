"""Ejercicio I6 - Precios en varias divisas
Un marketplace vende en EUR, USD y GBP. Para sumar o comparar precios se pasan
antes a euros con las tasas de la clase."""

class Precio:
    # cuantos euros vale 1 unidad de cada divisa
    TASAS_A_EUR = {"EUR": 1.0, "USD": 0.92, "GBP": 1.17}
    def __init__(self, cantidad, divisa="EUR"):
        self.cantidad = round(cantidad, 2)
        self.divisa = divisa
    def en_euros(self):
        return self.cantidad * Precio.TASAS_A_EUR[self.divisa]
    def convertir_a(self, divisa):
        # el constructor ya redondea a 2 decimales
        return Precio(self.en_euros() / Precio.TASAS_A_EUR[divisa], divisa)
    def __add__(self, otro):
        total_eur = self.en_euros() + otro.en_euros()
        # el resultado va en la divisa del primero
        return Precio(total_eur / Precio.TASAS_A_EUR[self.divisa], self.divisa)
    def __mul__(self, numero):
        return Precio(self.cantidad * numero, self.divisa)
    def __eq__(self, otro):
        return round(self.en_euros(), 2) == round(otro.en_euros(), 2)
    def __lt__(self, otro):
        return self.en_euros() < otro.en_euros()
    def __float__(self):
        return round(self.en_euros(), 2)
    @classmethod
    def actualizar_tasa(cls, divisa, tasa):
        cls.TASAS_A_EUR[divisa] = tasa
    def __str__(self):
        return f"{self.cantidad:.2f} {self.divisa}"

auriculares = Precio(59.90)
cable = Precio(12.50, "USD")
funda = Precio(15, "GBP")
print(auriculares + cable)
print(cable + auriculares)
print(funda.convertir_a("EUR"), funda.convertir_a("USD"))
print(cable * 3)
print(Precio(9.20) == Precio(10, "USD"), Precio(9.20) is Precio(10, "USD"))
catalogo = [auriculares, cable, funda]
print("Más barato:", min(catalogo), "| Más caro:", max(catalogo))
print("Total en EUR:", round(sum([float(p) for p in catalogo]), 2))
Precio.actualizar_tasa("USD", 0.95)
print(cable.convertir_a("EUR"), float(cable))
