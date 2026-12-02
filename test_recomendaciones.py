"""Consejos concretos que evitan la generación lenta y respetan el contexto."""
import unittest
from unittest.mock import MagicMock

from chatbot import Chatbot
from recomendaciones import recomendacion


class PruebasRecomendaciones(unittest.TestCase):
    def test_recomendaciones_sin_llamar_ollama_y_cambio_de_tema(self):
        modelo = MagicMock()
        bot = Chatbot(ruta_memoria=':memory:', modelo_local=modelo)
        try:
            resultado = bot.responder('que materiales me recomendarías para iniciar una construcción sencilla')
            self.assertEqual(resultado.id_respuesta, 'recomendacion-construccion')
            self.assertIn('tablones y adoquín', resultado.texto)
            self.assertTrue(resultado.fuentes)
            self.assertEqual(bot.responder('y para explorar?').id_respuesta, 'recomendacion-exploracion')
            self.assertEqual(bot.responder('y para supervivencia?').id_respuesta, 'recomendacion-supervivencia')
            self.assertEqual(len(bot.memoria.turnos(bot.chat)), 3)
            modelo.responder.assert_not_called()
        finally:
            bot.memoria.conexion.close()

    def test_no_confunde_receta_o_expedicion_especializada(self):
        for pregunta in ['como fabrico una casa', 'que recomiendas para explorar el Nether', 'que consejos tienes para explorar cuevas', 'recomiendame una pelicula']:
            with self.subTest(pregunta=pregunta):
                self.assertIsNone(recomendacion(pregunta))

    def test_formas_naturales(self):
        for pregunta in ['que material uso para una casa', 'recomiendame bloques para construir', 'qué materiales son mejores para construcción']:
            self.assertEqual(recomendacion(pregunta), 'recomendacion-construccion')
        self.assertEqual(recomendacion('consejos para una casa bonita'), 'recomendacion-estilo')
