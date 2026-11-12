class Notificacion:
    def __init__(self, destinatario):
        self.destinatario = destinatario


class Email(Notificacion):
    def enviar_email(self):
        print(f"Enviando EMAIL a {self.destinatario}")


class SMS(Notificacion):
    def enviar_sms(self):
        print(f"Enviando SMS a {self.destinatario}")


class WhatsApp(Notificacion):
    def enviar_whatsapp(self):
        print(f"Enviando WhatsApp a {self.destinatario}")


# Objetos de diferentes clases
notificaciones = [
    Email("alumno@correo.com"),
    SMS("600123456"),
    WhatsApp("600987654")
]


# Hay que identificar el tipo de objeto antes de actuar
for notificacion in notificaciones:
    if isinstance(notificacion, Email):
        notificacion.enviar_email()
    elif isinstance(notificacion, SMS):
        notificacion.enviar_sms()
    elif isinstance(notificacion, WhatsApp):
        notificacion.enviar_whatsapp()
