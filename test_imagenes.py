"""Comprueba relevancia, integridad y disponibilidad sin conexión de las imágenes."""
import hashlib
import unittest

from chatbot import Chatbot
from imagenes import BASE, catalogo, imagenes_relacionadas, imagenes_de_respuesta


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

    def test_cambio_material_no_hereda_imagenes_anteriores(self):
        bot = Chatbot(ruta_memoria=':memory:')
        try:
            bot.responder('como se craftea un pico de diamante')
            for pregunta, esperado in [('y un pico de piedra?', 'stone_pickaxe'), ('y uno de hierro?', 'iron_pickaxe')]:
                resultado = bot.responder(pregunta)
                fila = bot.filas[bot.indices[resultado.id_respuesta]]
                contexto = bot.memoria.turnos(bot.chat)[-1]['resultado']['consulta_contexto']
                imagenes = imagenes_de_respuesta(contexto, fila)
                self.assertEqual(imagenes[0]['id'], esperado)
                self.assertFalse({'diamond', 'diamond_pickaxe'} & {i['id'] for i in imagenes})
        finally:
            bot.memoria.conexion.close()

    def test_receta_guardada_con_contexto_antiguo(self):
        fila = {'id_respuesta': 'receta-pickaxe-stone', 'consulta_cubierta': 'Cómo fabricar pico de piedra'}
        imagenes = imagenes_de_respuesta('como crafteo pico de diamante y uno de piedra', fila)
        self.assertEqual(imagenes[0]['id'], 'stone_pickaxe')
        self.assertNotIn('diamond', [i['id'] for i in imagenes])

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
