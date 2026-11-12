class Notificacion:
    def __init__(self, destinatario):
        self.destinatario = destinatario

    def enviar(self):
        print("Enviando notificación genérica")


class Email(Notificacion):
    def enviar(self):
        print(f"Enviando EMAIL a {self.destinatario}")


class SMS(Notificacion):
    def enviar(self):
        print(f"Enviando SMS a {self.destinatario}")


class WhatsApp(Notificacion):
    def enviar(self):
        print(f"Enviando WhatsApp a {self.destinatario}")


# Objetos de diferentes clases
notificaciones = [
    Email("alumno@correo.com"),
    SMS("600123456"),
    WhatsApp("600987654")
]


# Una misma llamada sirve para todos los objetos
for notificacion in notificaciones:
    notificacion.enviar()


# Ampliación: añadir otro canal sin cambiar el bucle
class Telegram(Notificacion):
    def enviar(self):
        print(f"Enviando TELEGRAM a {self.destinatario}")


notificaciones.append(Telegram("@alumno"))

print()
for notificacion in notificaciones:
    notificacion.enviar()
