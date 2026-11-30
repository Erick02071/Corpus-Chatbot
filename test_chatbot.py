"""Regresiones del chat directo y de la memoria persistente."""
import tempfile
import unittest
from pathlib import Path

from chatbot import Chatbot


class PruebasChatbot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bot = Chatbot(ruta_memoria=':memory:')

    def setUp(self):
        self.bot.reiniciar()

    def test_respuestas_directas_sin_elegir_preguntas(self):
        for pregunta, contenido in (
            ('¿Dónde encuentro diamantes?', 'pico de hierro'),
            ('¿Cómo hago un portal al Nether?', 'obsidiana'),
            ('¿Cómo reproduzco aldeanos?', 'camas'),
            ('¿Cómo consigo lapis lazuli?', 'lapislázuli'),
            ('¿Cómo fabrico una mesa de encantamientos?', '2 diamantes'),
        ):
            with self.subTest(pregunta=pregunta):
                respuesta = self.bot.responder(pregunta)
                self.assertIn(contenido, respuesta.texto)
                self.assertFalse(respuesta.opciones)
                self.assertTrue(respuesta.fuente)

    def test_invocacion_wither(self):
        for pregunta in ('como invocar al wither', '¿Cómo hago aparecer al Wither?', '¿Qué necesito para invocar al Wither?'):
            with self.subTest(pregunta=pregunta):
                self.bot.reiniciar()
                respuesta = self.bot.responder(pregunta)
                self.assertEqual(respuesta.id_respuesta, 'base-wither')
                self.assertIn('4 bloques', respuesta.texto)
                self.assertIn('3 calaveras', respuesta.texto)
                self.assertIn('formando una T', respuesta.texto)
                self.assertTrue(respuesta.fuentes)

    def test_esqueletos_wither_no_son_invocacion_del_jefe(self):
        respuesta = self.bot.responder('¿Dónde aparecen los esqueletos del Wither?')
        self.assertNotEqual(respuesta.estado, 'fuera_de_tema')
        self.assertNotEqual(respuesta.id_respuesta, 'base-wither')

    def test_peces_no_devuelve_aldeanos(self):
        respuesta = self.bot.responder('¿Cómo reproduzco peces?')
        self.assertIn('peces', respuesta.texto.lower())
        self.assertNotIn('camas', respuesta.texto.lower())

    def test_fuera_de_tema_tiene_humor_y_busqueda(self):
        for pregunta in ('como hacer una pizza', 'precio del dolar', 'capital de Francia'):
            respuesta = self.bot.responder(pregunta)
            self.assertEqual(respuesta.estado, 'fuera_de_tema')
            self.assertIn('duckduckgo.com', respuesta.enlace_recomendado)
            self.assertFalse(respuesta.id_respuesta)

    def test_nueva_pregunta_cambia_el_tema(self):
        self.bot.responder('Como criar aldeanos')
        respuesta = self.bot.responder('¿Cómo vuelo con elytra?')
        self.assertIn('planeo', respuesta.texto)

    def test_version_y_seguimiento_conservan_el_tema(self):
        self.bot.responder('Como criar aldeanos')
        self.bot.responder('1.21.2')
        respuesta = self.bot.responder('y que comida necesitan')
        self.assertIn('Tres panes', respuesta.texto)
        self.assertEqual(self.bot.version, '1.21.2')

    def test_alias_y_errores_frecuentes(self):
        for consulta in ('Quiero volar con las alas', 'Como ago para bolar con elitras'):
            respuesta = self.bot.responder(consulta)
            self.assertIn('planeo', respuesta.texto)

    def test_quitar_encantamiento(self):
        respuesta = self.bot.responder('Quiero quitar un enchant de mi espada')
        self.assertEqual(respuesta.id_respuesta, 'respuesta-354611')

    def test_gato_creeper(self):
        respuesta = self.bot.responder('Por qué se asusta el creeper con mi gato')
        self.assertEqual(respuesta.id_respuesta, 'respuesta-345874')

    def test_version_incompatible_se_identifica(self):
        self.bot.version = '1.21.2'
        respuesta = self.bot.responder('Mi caballo no atraviesa el portal del Nether.')
        self.assertEqual(respuesta.estado, 'version_sin_verificar')

    def test_no_responde_con_borradores(self):
        self.assertFalse(any(r['estado_revision'] == 'borrador_con_fuente' for r in self.bot.filas))

    def test_tema_incompleto_se_aclara_en_chat(self):
        respuesta = self.bot.responder('tortuga')
        self.assertEqual(respuesta.estado, 'aclaracion')
        self.assertFalse(respuesta.opciones)

    def test_una_pregunta_no_inventa_un_dato(self):
        antes = self.bot.memoria.resumen()['datos']
        self.bot.responder('¿Cuántas ovejas tengo en mi granja?')
        self.assertEqual(self.bot.memoria.resumen()['datos'], antes)

    def test_arbol_entrenado_con_intenciones(self):
        self.assertGreater(len(self.bot.arbol.classes_), 5)
        self.assertGreater(self.bot.arbol.tree_.node_count, 1)

    def test_persistencia_y_aislamiento(self):
        with tempfile.TemporaryDirectory() as carpeta:
            ruta = str(Path(carpeta) / 'memoria.sqlite3')
            primero = Chatbot(usuario='ana', ruta_memoria=ruta)
            primero.responder('aprende que mi base esta en X 100 Y 64 Z 200')
            primero.responder('¿Cómo vuelo con elytra?')
            primero.responder('gracias')
            self.assertEqual(primero.memoria.resumen()['expresiones'], 1)
            anterior = primero.chat
            segundo = Chatbot(usuario='ana', ruta_memoria=ruta)
            respuesta = segundo.responder('donde esta mi base')
            self.assertIn('100', respuesta.texto)
            self.assertEqual(respuesta.origen, 'enseñado_por_usuario')
            self.assertTrue(segundo.memoria.expresion('volar elitros'))
            segundo.abrir_chat(anterior)
            self.assertGreater(len(segundo.memoria.turnos(anterior)), 0)
            otro = Chatbot(usuario='juan', ruta_memoria=ruta)
            self.assertFalse(otro.memoria.conocimientos())
            with self.assertRaises(ValueError):
                otro.abrir_chat(anterior)
            for bot in (primero, segundo, otro):
                bot.memoria.conexion.close()

    def test_ensenanza_ajena_no_se_guarda(self):
        antes = self.bot.memoria.resumen()['datos']
        self.bot.responder('aprende que la capital de Francia es Paris')
        self.assertEqual(self.bot.memoria.resumen()['datos'], antes)

    def test_dos_preguntas_se_responden_sin_menu(self):
        respuesta = self.bot.responder('¿Cómo hago un portal al Nether? ¿Cómo consigo diamantes?')
        self.assertEqual(respuesta.estado, 'respuesta_compuesta')
        self.assertIn('obsidiana', respuesta.texto)
        self.assertIn('pico de hierro', respuesta.texto)
        self.assertGreater(len(respuesta.fuentes), 1)
        self.assertFalse(respuesta.opciones)

    def test_correccion_retira_asociacion_aprendida(self):
        self.bot.responder('quiero volar con las alas')
        self.bot.responder('gracias')
        self.assertTrue(self.bot.memoria.expresion('volar elitros'))
        self.bot.responder('no me sirvio')
        self.assertFalse(self.bot.memoria.expresion('volar elitros'))
        self.bot.responder('gracias')
        self.assertFalse(self.bot.memoria.expresion('volar elitros'))


if __name__ == '__main__':
    unittest.main()
