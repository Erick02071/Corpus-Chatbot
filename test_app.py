"""Comprueba los flujos de conversación de la interfaz web."""
import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest


class PruebasInterfaz(unittest.TestCase):
    def test_conversacion_completa(self):
        app = AppTest.from_file(str(Path(__file__).with_name('app.py')), default_timeout=40).run()
        self.assertFalse(app.exception)
        app.chat_input[0].set_value('¿Dónde encuentro diamantes?').run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.session_state['historial']), 2)
        opciones = [b for b in app.button if b.key and b.key.startswith('opcion_')]
        self.assertTrue(opciones)
        opciones[0].click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.session_state['historial']), 4)
        app.text_input(key='version_usuario').set_value('1.21.2').run()
        self.assertEqual(app.session_state['bot'].version, '1.21.2')
        app.chat_input[0].set_value('¿Cómo vuelo con elytra?').run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.session_state['historial']), 6)
        nueva = next(b for b in app.button if b.label == 'Nueva conversación')
        nueva.click().run()
        self.assertFalse(app.exception)
        self.assertFalse(app.session_state['historial'])
        self.assertEqual(app.session_state['version_usuario'], '')

    def test_sesiones_independientes(self):
        ruta = str(Path(__file__).with_name('app.py'))
        primera = AppTest.from_file(ruta, default_timeout=40).run()
        segunda = AppTest.from_file(ruta, default_timeout=40).run()
        primera.button(key='ejemplo_0').click().run()
        self.assertEqual(len(primera.session_state['historial']), 2)
        self.assertFalse(segunda.session_state['historial'])
        self.assertIsNot(primera.session_state['bot'], segunda.session_state['bot'])


if __name__ == '__main__':
    unittest.main()
