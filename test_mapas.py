"""El mapa se enlaza, sin presentar coordenadas inventadas como hallazgos."""
import unittest

from chatbot import Chatbot
from mapas import enlace_chunkbase

ENLACE = 'https://www.chunkbase.com/apps/seed-map#seed=1234567&platform=java_26_3&dimension=overworld&x=0&z=0'


class PruebasMapas(unittest.TestCase):
    def test_parametros_de_enlace(self):
        datos = enlace_chunkbase('Revisa ' + ENLACE)
        self.assertEqual(datos['semilla'], '1234567')
        self.assertEqual(datos['plataforma'], 'java_26_3')
        self.assertEqual(datos['dimension'], 'overworld')

    def test_no_acepta_otro_host_o_semilla_invalida(self):
        for enlace in [ENLACE.replace('chunkbase.com', 'chunkbase.com.ejemplo.net'),
                       ENLACE.replace('1234567', '9999999999999999999'),
                       ENLACE.replace('1234567', 'texto')]:
            self.assertIsNone(enlace_chunkbase(enlace))

    def test_chat_ofrece_mapa_sin_afirmar_ubicaciones(self):
        bot = Chatbot(ruta_memoria=':memory:')
        try:
            resultado = bot.responder('¿Dónde hay una aldea? ' + ENLACE)
            self.assertEqual(resultado.estado, 'referencia_mapa')
            self.assertEqual(resultado.enlace_recomendado, ENLACE)
            self.assertIn('no he calculado ni comprobado', resultado.texto)
            self.assertFalse(resultado.id_respuesta)
        finally:
            bot.memoria.conexion.close()
