"""Ejercicio I1 - Historial de conversación de un asistente · IA Generativa
Dos clases relacionadas por composición: Conversacion guarda objetos Mensaje.
El mensaje de sistema nunca se borra al recortar el historial."""

class Mensaje:
    ROLES_VALIDOS = ("system", "user", "assistant")
    def __init__(self, rol, contenido):
        self.rol = rol
        self.contenido = contenido
    def tokens(self):
        # 1 token por palabra
        return len(self.contenido.split())
    def a_dict(self):
        return {"role": self.rol, "content": self.contenido}
    def __str__(self):
        return f"[{self.rol}] {self.contenido}"

class Conversacion:
    def __init__(self, max_tokens):
        self.max_tokens = max_tokens
        self.__mensajes = []
    def agregar(self, rol, contenido):
        if rol not in Mensaje.ROLES_VALIDOS:
            return False
        else:
            self.__mensajes.append(Mensaje(rol, contenido))
            self._recortar()
            return True
    def __iadd__(self, tupla):
        rol, contenido = tupla
        self.agregar(rol, contenido)
        # += tiene que devolver el propio objeto
        return self
    def tokens_totales(self):
        total = 0
        for mensaje in self.__mensajes:
            total += mensaje.tokens()
        return total
    def _recortar(self):
        while self.tokens_totales() > self.max_tokens:
            borrado = False
            for mensaje in self.__mensajes:
                if mensaje.rol != "system":
                    self.__mensajes.remove(mensaje)
                    borrado = True
                    break
            # si solo queda el system no se puede borrar nada mas
            if borrado == False:
                break
    def __len__(self):
        return len(self.__mensajes)
    def __contains__(self, palabra):
        for mensaje in self.__mensajes:
            if palabra.lower() in mensaje.contenido.lower():
                return True
        return False
    def para_api(self):
        lista = []
        for mensaje in self.__mensajes:
            lista.append(mensaje.a_dict())
        return lista
    def __str__(self):
        lineas = []
        for mensaje in self.__mensajes:
            lineas.append(str(mensaje))
        return "\n".join(lineas)

conv = Conversacion(max_tokens=30)
conv += ("system", "Eres el asistente de siniestros de Seguros Brisamar")
conv += ("user", "Quiero dar un parte de mi coche")
conv += ("assistant", "Claro, ¿cuál es la matrícula del vehículo?")
print(conv.agregar("cliente", "Hola"))
print(len(conv), conv.tokens_totales())
conv += ("user", "Es la 4821 KLM y el golpe fue en un parking")
print(len(conv), conv.tokens_totales())
print(conv)
print("matrícula" in conv, "COCHE" in conv)
print(conv.para_api()[0])
