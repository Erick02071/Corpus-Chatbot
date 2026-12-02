"""Pruebas de la conversación web, historial y espacios de memoria."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

from streamlit.testing.v1 import AppTest


class PruebasInterfaz(unittest.TestCase):
    def setUp(self):
        self.temporal = tempfile.TemporaryDirectory()
        self.entorno = patch.dict(os.environ, {'MINECRAFT_MEMORIA_DB': str(Path(self.temporal.name) / 'memoria.sqlite3'), 'MINECRAFT_IA_LOCAL': '0'})
        self.entorno.start()

    def tearDown(self):
        self.entorno.stop()
        # Windows mantiene conexiones abiertas mientras AppTest conserva su sesión.
        self.temporal.cleanup()

    def nueva_app(self, espacio=None):
        app = AppTest.from_file(str(Path(__file__).with_name('app.py')), default_timeout=40)
        # AppTest no ejecuta JavaScript; el componente del navegador se prueba aparte.
        app.query_params['espacio'] = espacio or uuid4().hex
        return app.run()

    def cerrar(self, *apps):
        for app in apps:
            app.session_state['bot'].memoria.conexion.close()

    def test_conversacion_directa_y_recuperacion(self):
        app = self.nueva_app()
        try:
            self.assertFalse(app.exception)
            self.assertEqual(app.get('progress')[0].value, 0)
            app.chat_input[0].set_value('¿Dónde encuentro diamantes?').run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.session_state['historial']), 2)
            self.assertEqual(app.get('progress')[0].value, 5)
            self.assertIn('pico de hierro', app.session_state['historial'][-1]['texto'])
            self.assertFalse([b for b in app.button if b.key and b.key.startswith('opcion_')])
            app.text_input(key='version_usuario').set_value('1.21.2').run()
            app.chat_input[0].set_value('¿Cómo vuelo con elytra?').run()
            self.assertFalse(app.exception)
            self.assertEqual(len(app.session_state['historial']), 4)
            anterior = app.session_state['bot'].chat
            app.button(key='nuevo_chat').click().run()
            self.assertFalse(app.session_state['historial'])
            self.assertEqual(app.get('progress')[0].value, 0)
            app.button(key='chat_' + anterior).click().run()
            self.assertEqual(len(app.session_state['historial']), 4)
            self.assertEqual(app.get('progress')[0].value, 10)
        finally:
            self.cerrar(app)

    def test_memoria_sobrevive_a_recargar_y_es_privada_por_espacio(self):
        primera = self.nueva_app('a' * 32)
        segunda = None
        otra = None
        try:
            primera.chat_input[0].set_value('aprende que mi base esta en X 100 Y 64 Z 200').run()
            self.assertFalse(primera.exception)
            segunda = self.nueva_app('a' * 32)
            segunda.chat_input[0].set_value('donde esta mi base').run()
            self.assertFalse(segunda.exception)
            self.assertIn('100', segunda.session_state['historial'][-1]['texto'])
            otra = self.nueva_app('b' * 32)
            self.assertFalse(otra.session_state['bot'].memoria.conocimientos())
            self.assertFalse(otra.session_state['historial'])
        finally:
            self.cerrar(*[a for a in (primera, segunda, otra) if a])

    def test_feedback_aprende_expresion(self):
        app = self.nueva_app()
        try:
            app.chat_input[0].set_value('quiero volar con las alas').run()
            boton = next(b for b in app.button if b.label == 'Me sirvió')
            boton.click().run()
            self.assertFalse(app.exception)
            self.assertEqual(app.session_state['bot'].memoria.resumen()['expresiones'], 1)
        finally:
            self.cerrar(app)

    def test_receta_y_material_en_turnos_separados(self):
        app = self.nueva_app()
        try:
            app.chat_input[0].set_value('como se craftea un pico').run()
            self.assertEqual(app.session_state['historial'][-1]['estado'], 'aclaracion_receta')
            app.chat_input[0].set_value('el material es de netherita').run()
            self.assertFalse(app.exception)
            self.assertEqual(app.session_state['historial'][-1]['id_respuesta'], 'receta-pickaxe-netherita')
            self.assertIn('plantilla de mejora', app.session_state['historial'][-1]['texto'])
        finally:
            self.cerrar(app)

    def test_historial_lateral_busqueda_y_chat_seleccionado(self):
        app = self.nueva_app('c' * 32)
        recargada = None
        try:
            app.chat_input[0].set_value('como se craftea un pico').run()
            primero = app.session_state['bot'].chat
            app.button(key='nuevo_chat').click().run()
            app.chat_input[0].set_value('como invocar al wither').run()
            segundo = app.session_state['bot'].chat
            self.assertTrue(app.button(key='chat_' + primero))
            self.assertTrue(app.button(key='chat_' + segundo))
            app.text_input(key='buscar_chats').set_value('pico').run()
            self.assertFalse([b for b in app.button if b.key == 'chat_' + segundo])
            app.button(key='chat_' + primero).click().run()
            self.assertEqual(app.query_params['chat'], [primero])
            recargada = AppTest.from_file(str(Path(__file__).with_name('app.py')), default_timeout=40)
            recargada.query_params['espacio'] = 'c' * 32
            recargada.query_params['chat'] = primero
            recargada.run()
            self.assertFalse(recargada.exception)
            self.assertEqual(recargada.session_state['bot'].chat, primero)
            recargada.chat_input[0].set_value('de netherita').run()
            self.assertEqual(recargada.session_state['historial'][-1]['id_respuesta'], 'receta-pickaxe-netherita')
        finally:
            self.cerrar(*[a for a in (app, recargada) if a])


if __name__ == '__main__':
    unittest.main()
