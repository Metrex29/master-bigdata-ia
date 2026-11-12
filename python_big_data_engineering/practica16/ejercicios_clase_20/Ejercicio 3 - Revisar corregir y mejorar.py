"""Ejercicio 3 - Revisar, corregir y mejorar los ejemplos resueltos
3.1 Polimorfismo: el "Botón Mágico"
3.2 Herencia múltiple: el "Súper Héroe con Doble Poder"
"""

# =====================================================================
# 3.1 Polimorfismo: el "Botón Mágico"
# =====================================================================
# Qué he corregido / mejorado:
# - Animal.hacer_sonido() hacía `pass` y devolvía None. Ahora devuelve un
#   sonido genérico, así un Animal sin subclase no imprime "None".
# - Se añade el atributo `nombre` (en la superclase) y el método
#   presentarse(), que usa hacer_sonido() de cada subclase.
# - Se quita el bloque "Salida Esperada" con prints fijos: no comprobaba
#   nada, solo repetía texto.
# - Nueva subclase Vaca para demostrar que el bucle no cambia, y Cachorro
#   (hija de Perro) que reutiliza el sonido del padre con super().

class Animal:
    def __init__(self, nombre):
        self.nombre = nombre
    def hacer_sonido(self):
        return "..."
    def presentarse(self):
        # misma llamada para todos: cada subclase pone su sonido
        return f"{self.nombre} ({type(self).__name__}) hace: {self.hacer_sonido()}"

class Perro(Animal):
    def hacer_sonido(self):
        return "¡Guau! ¡Guau!"

class Gato(Animal):
    def hacer_sonido(self):
        return "¡Miau! ¡Miau!"

class Pato(Animal):
    def hacer_sonido(self):
        return "¡Cuac! ¡Cuac!"

class Vaca(Animal):
    def hacer_sonido(self):
        return "¡Muuu!"

class Cachorro(Perro):
    def hacer_sonido(self):
        # reutiliza el sonido del perro y lo hace más agudo
        return super().hacer_sonido().replace("Guau", "Guí")

animales_en_el_zoo = [Perro("Toby"), Gato("Misi"), Pato("Donald"), Vaca("Lola"), Cachorro("Rocky"), Animal("Desconocido")]

print("--- El botón mágico para hacer sonidos ---")
for animal in animales_en_el_zoo:
    print(animal.presentarse())
print()


# =====================================================================
# 3.2 Herencia múltiple: el "Súper Héroe con Doble Poder"
# =====================================================================
# Qué he corregido / mejorado:
# - El nombre de la clase llevaba tilde (SúperHeroeCombinado). Python lo
#   admite, pero no es buena práctica: ahora es SuperHeroeCombinado.
# - El original mezclaba super().__init__() con HeroeTelarana.__init__(self).
#   Funcionaba de casualidad (porque HeroeVolador no llama a super()), pero
#   si un padre usa super() se ejecutaría un constructor dos veces. Ahora
#   todos los constructores son cooperativos: reciben lo suyo y pasan el
#   resto con **kwargs a super().__init__(), respetando el MRO.
# - Cada poder tiene su propio atributo (altura máxima y alcance).
# - Se añade un tercer poder (HeroeFuerza) sin cambiar la clase hija más
#   que en su lista de padres.
# - Se quitan los prints fijos de "Salida Esperada".

class HeroeVolador:
    def __init__(self, altura_maxima, **kwargs):
        self.altura_maxima = altura_maxima
        print("Poder: Capacidad de Volar!")
        super().__init__(**kwargs)
    def volar(self):
        return f"Estoy volando por el cielo a {self.altura_maxima} m."

class HeroeTelarana:
    def __init__(self, alcance_telarana, **kwargs):
        self.alcance_telarana = alcance_telarana
        print("Poder: Capacidad de Lanzar Telarañas!")
        super().__init__(**kwargs)
    def lanzar_telarana(self):
        return f"¡Zas! Telaraña lanzada a {self.alcance_telarana} m."

class HeroeFuerza:
    def __init__(self, toneladas, **kwargs):
        self.toneladas = toneladas
        print("Poder: Súper Fuerza!")
        super().__init__(**kwargs)
    def levantar(self):
        return f"Levanto {self.toneladas} toneladas sin esfuerzo."

class SuperHeroeCombinado(HeroeVolador, HeroeTelarana, HeroeFuerza):
    def __init__(self, nombre, **kwargs):
        # una sola llamada: super() recorre todos los padres por el MRO
        super().__init__(**kwargs)
        self.nombre = nombre
        print(f"¡{self.nombre} ha nacido con poderes combinados!")
    def presentarse(self):
        return f"Hola, soy {self.nombre} y tengo poderes de volar, lanzar telarañas y súper fuerza."

mi_super_heroe = SuperHeroeCombinado("Capitán Combinado", altura_maxima=3000, alcance_telarana=50, toneladas=20)

print(f"\n{mi_super_heroe.presentarse()}")
print(f"¡Mira, puede! {mi_super_heroe.volar()}")
print(f"¡Y también puede! {mi_super_heroe.lanzar_telarana()}")
print(f"¡Y además! {mi_super_heroe.levantar()}")
print([clase.__name__ for clase in SuperHeroeCombinado.__mro__])
