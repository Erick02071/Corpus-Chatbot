"""Comprueba relevancia, integridad y disponibilidad sin conexión de las imágenes."""
import hashlib
import unittest

from chatbot import Chatbot
from imagenes import BASE, catalogo, imagenes_relacionadas


class PruebasImagenes(unittest.TestCase):
    def test_imagen_principal_del_tema(self):
        for consulta, identificador in [('donde consigo diamantes', 'diamond'),
                                        ('como invocar al wither', 'wither'),
                                        ('como reproduzco aldeanos', 'villager')]:
            with self.subTest(consulta=consulta):
                imagenes = imagenes_relacionadas(consulta)
                self.assertTrue(imagenes)
                self.assertEqual(imagenes[0]['id'], identificador)

    def test_sin_coincidencia_no_inventa_imagen(self):
        self.assertFalse(imagenes_relacionadas('precio del dolar'))

    def test_catalogo_local_integro(self):
        self.assertGreater(len(catalogo()), 500)
        for imagen in catalogo():
            contenido = (BASE / imagen['archivo']).read_bytes()
            self.assertTrue(contenido.startswith(b'\x89PNG\r\n\x1a\n'))
            self.assertEqual(hashlib.sha256(contenido).hexdigest(), imagen['sha256'])

    def test_nuevas_respuestas_con_atribucion(self):
        bot = Chatbot(ruta_memoria=':memory:')
        try:
            for pregunta, identificador in [('como evito perderme en las cuevas', 'extra-cuevas'),
                                            ('que pasa con mis objetos cuando muero', 'extra-muerte'),
                                            ('para que sirve la experiencia', 'extra-experiencia'),
                                            ('como encuentro una fortaleza del end', 'extra-fortaleza'),
                                            ('la obsidiana protege de explosiones', 'extra-obsidiana')]:
                bot.reiniciar()
                with self.subTest(pregunta=pregunta):
                    respuesta = bot.responder(pregunta)
                    self.assertEqual(respuesta.id_respuesta, identificador)
                    self.assertTrue(bot.filas[bot.indices[identificador]]['atribuciones'])
        finally:
            bot.memoria.conexion.close()


if __name__ == '__main__':
    unittest.main()
