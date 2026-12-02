"""Recetas, reconocimiento del dominio y aclaraciones reales de conversación."""
import tempfile
import unittest
from pathlib import Path

from chatbot import Chatbot
from juego import Vocabulario


class PruebasJuego(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bot = Chatbot(ruta_memoria=':memory:')

    def setUp(self):
        self.bot.reiniciar()

    @classmethod
    def tearDownClass(cls):
        cls.bot.memoria.conexion.close()

    def test_reproduce_ambas_capturas(self):
        respuesta = self.bot.responder('como se craftea un pico')
        self.assertEqual(respuesta.estado, 'aclaracion_receta')
        self.assertNotIn('bloque más lento', respuesta.texto)
        for frase in ['de netherita', 'el material es de netherita']:
            respuesta = self.bot.responder(frase)
            self.assertEqual(respuesta.id_respuesta, 'receta-pickaxe-netherita')
            self.assertIn('mesa de herrería', respuesta.texto)
            self.assertIn('plantilla de mejora', respuesta.texto)
            self.assertNotEqual(respuesta.estado, 'fuera_de_tema')

    def test_recetas_con_preguntas_distintas(self):
        for pregunta, contenido in [
            ('¿Cómo se fabrica un pico de hierro?', '3 lingotes de hierro y 2 palos'),
            ('¿Cómo crafteo una espada de diamante?', '2 diamantes y 1 palo'),
            ('¿Cómo hago un casco de hierro?', '5 lingotes de hierro'),
            ('¿Qué necesito para un pico de netherita?', 'plantilla de mejora'),
            ('¿Cómo mejoro mi pico a netherita?', 'mesa de herrería'),
            ('¿Cómo crafteo un cofre?', '8 tablones'),
            ('¿Cómo fabrico una mesa de herrería?', '2 lingotes de hierro y 4 tablones'),
        ]:
            self.bot.reiniciar()
            with self.subTest(pregunta=pregunta):
                respuesta = self.bot.responder(pregunta)
                self.assertIn(contenido, respuesta.texto)
                self.assertTrue(respuesta.fuente)

    def test_material_nuevo_sustituye_al_anterior(self):
        self.bot.responder('como crafteo un pico de hierro')
        respuesta = self.bot.responder('de diamante')
        self.assertEqual(respuesta.id_respuesta, 'receta-pickaxe-diamond')

    def test_consulta_nueva_no_hereda_el_pico(self):
        self.bot.responder('como crafteo un pico')
        respuesta = self.bot.responder('como reproduzco aldeanos')
        self.assertEqual(respuesta.id_respuesta, 'base-aldeanos')

    def test_cambia_segun_version(self):
        self.bot.version = '1.19.4'
        respuesta = self.bot.responder('como crafteo un pico de netherita')
        self.assertEqual(respuesta.id_respuesta, 'receta-pickaxe-netherita-anterior')
        self.assertIn('no se usa plantilla', respuesta.texto)
        self.bot.version = '1.15.2'
        respuesta = self.bot.responder('como crafteo un pico de netherita')
        self.assertIn('no incluye ese material', respuesta.texto)

    def test_vocabulario_extenso_y_bilingue(self):
        vocabulario = Vocabulario()
        self.assertGreater(len(vocabulario.terminos), 800)
        for termino in ['netherita', 'netherite', 'ajolote', 'warden', 'breeze', 'amatista', 'cobre', 'escombros ancestrales']:
            with self.subTest(termino=termino):
                self.assertTrue(vocabulario.reconocer(termino))

    def test_conocer_termino_no_inventa_respuesta(self):
        for pregunta in ['cuanto pesa el warden', 'cuanto pesa el breeze', 'como crafteo un objeto inventado xyz', 'como crafteo un tridente']:
            self.bot.reiniciar()
            with self.subTest(pregunta=pregunta):
                respuesta = self.bot.responder(pregunta)
                self.assertNotEqual(respuesta.estado, 'fuera_de_tema')
                self.assertFalse(respuesta.id_respuesta)

    def test_catalogo_bilingue_y_referencias_nuevas(self):
        for pregunta in ['como fabrico un catalejo', 'como crafteo un spyglass']:
            self.bot.reiniciar()
            respuesta = self.bot.responder(pregunta)
            self.assertEqual(respuesta.id_respuesta, 'catalogo-receta-spyglass')
            self.assertIn('2 × lingote de cobre', respuesta.texto)
            self.assertIn('1 × fragmento de amatista', respuesta.texto)
        self.bot.reiniciar()
        respuesta = self.bot.responder('que hace el warden')
        self.assertEqual(respuesta.id_respuesta, 'mundo-warden')
        self.assertIn('Overworld', respuesta.texto)
        self.assertIn('ciego', respuesta.texto)

    def test_aclaracion_sobrevive_a_recargar(self):
        with tempfile.TemporaryDirectory() as temporal:
            ruta = Path(temporal) / 'memoria.sqlite3'
            primero = Chatbot(usuario='prueba', ruta_memoria=ruta)
            primero.responder('como se craftea un pico')
            chat = primero.chat
            primero.memoria.conexion.close()
            segundo = Chatbot(usuario='prueba', ruta_memoria=ruta)
            try:
                segundo.abrir_chat(chat)
                respuesta = segundo.responder('el material es de netherita')
                self.assertEqual(respuesta.id_respuesta, 'receta-pickaxe-netherita')
            finally:
                segundo.memoria.conexion.close()


if __name__ == '__main__':
    unittest.main()
