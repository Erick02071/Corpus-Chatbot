"""Comprueba hechos calculados, límites de versión y atribución del corpus nuevo."""
import json
import unittest
from collections import Counter
from unittest.mock import MagicMock

from chatbot import Chatbot
from enciclopedia import BASE


class PruebasEnciclopedia(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.modelo = MagicMock()
        cls.bot = Chatbot(ruta_memoria=':memory:', modelo_local=cls.modelo)

    @classmethod
    def tearDownClass(cls):
        cls.bot.memoria.conexion.close()

    def setUp(self):
        self.bot.reiniciar()
        self.modelo.reset_mock()

    def test_biomas_recuento_real_del_catalogo_sin_generacion(self):
        resultado = self.bot.responder('cuantos biomas hay en el mundo?')
        datos = json.loads((BASE / 'biomes.json').read_text(encoding='utf-8'))
        naturales = [b for b in datos if b['name'] != 'the_void']
        self.assertEqual(Counter(b['dimension'] for b in naturales), {'overworld':54, 'nether':5, 'end':5})
        self.assertIn(f'son {len(naturales)} biomas', resultado.texto)
        self.assertIn('Java 26.1', resultado.texto)
        self.assertTrue(resultado.fuentes)
        self.modelo.responder.assert_not_called()

    def test_versiones_no_se_presentan_como_universal(self):
        self.bot.version = '1.21.1'
        resultado = self.bot.responder('cuantos biomas hay')
        self.assertIn('son 63 biomas', resultado.texto)
        self.bot.version = '1.19'
        resultado = self.bot.responder('cuantos biomas hay')
        self.assertIn('no tiene un recuento propio', resultado.nota)
        self.assertIn('26.1', resultado.texto)

    def test_propiedades_especificas_sin_ollama(self):
        for pregunta, contenido in [('cuanta durabilidad tiene un pico de diamante','1561'),
                                    ('cuanto hambre restaura una manzana','4 puntos de hambre'),
                                    ('cual es el nivel maximo de fortuna','Nivel máximo normal: 3')]:
            self.bot.reiniciar()
            resultado = self.bot.responder(pregunta)
            self.assertEqual(resultado.estado, 'dato_enciclopedia')
            self.assertIn(contenido, resultado.texto)
        self.modelo.responder.assert_not_called()

    def test_wiki_atribuciones_y_definicion_directa(self):
        resultado = self.bot.responder('que es una tolva')
        self.assertEqual(resultado.estado, 'dato_enciclopedia')
        self.assertIn('tolva', resultado.texto.lower())
        fila = self.bot.filas[self.bot.indices[resultado.id_respuesta]]
        self.assertEqual(fila['atribuciones'][0]['sitio'], 'Minecraft Wiki')
        self.assertEqual(fila['atribuciones'][0]['licencia'], 'CC BY-NC-SA 3.0')
        self.assertIn('oldid=', fila['fuentes'][0])
        self.modelo.responder.assert_not_called()

    def test_explicacion_tecnica_desde_texto_con_respaldo(self):
        resultado = self.bot.responder('como se bloquea una tolva con redstone')
        self.assertEqual(resultado.estado, 'dato_enciclopedia')
        self.assertIn('bloqueada', resultado.texto)
        self.assertIn('señal de redstone', resultado.texto)
        self.assertTrue(resultado.fuentes)
        self.modelo.responder.assert_not_called()
