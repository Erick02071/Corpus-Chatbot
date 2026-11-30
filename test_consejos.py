"""Atajos, trucos y diagnóstico de bugs sin extrapolar entre versiones."""
import unittest

from chatbot import Chatbot
from reglas_chat import es_version


class PruebasConsejos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bot = Chatbot(ruta_memoria=':memory:')

    @classmethod
    def tearDownClass(cls):
        cls.bot.memoria.conexion.close()

    def setUp(self):
        self.bot.reiniciar()

    def test_preguntas_naturales_y_teclas(self):
        for pregunta, esperado in [
            ('¿Qué atajos de teclado hay en Minecraft?', 'tecnico-ayuda'),
            ('como veo las hitboxes', 'tecnico-hitboxes'),
            ('para que sirve F3 + B', 'tecnico-hitboxes'),
            ('como veo los bordes de chunks', 'tecnico-chunks'),
            ('como veo la durabilidad exacta', 'tecnico-durabilidad'),
            ('como recargo los chunks', 'tecnico-recargar-chunks'),
            ('como tomo una captura de pantalla', 'tecnico-captura'),
            ('como cambio a tercera persona', 'tecnico-camara'),
            ('como junto pilas del mismo objeto', 'tecnico-agrupar-pilas'),
            ('como paso objetos rapido a un cofre', 'tecnico-mover-pila'),
            ('como muevo todas las pilas del mismo objeto', 'tecnico-mover-iguales'),
            ('dame trucos utiles', 'tecnico-trucos'),
            ('¿Qué trucos útiles me recomiendas?', 'tecnico-trucos'),
        ]:
            self.bot.reiniciar()
            with self.subTest(pregunta=pregunta):
                respuesta = self.bot.responder(pregunta)
                self.assertEqual(respuesta.id_respuesta, esperado)
                self.assertTrue(respuesta.fuente)

    def test_bug_desconocido_pide_version_y_no_responde_mineria(self):
        respuesta = self.bot.responder('como duplicar diamantes con un bug')
        self.assertEqual(respuesta.estado, 'aclaracion_version')
        self.assertNotEqual(respuesta.id_respuesta, 'base-diamantes')
        respuesta = self.bot.responder('26.3')
        self.assertEqual(self.bot.version, '26.3')
        self.assertEqual(respuesta.estado, 'bug_sin_verificar')
        self.assertFalse(respuesta.id_respuesta)

    def test_bug_corregido_es_registro_historico(self):
        respuesta = self.bot.responder('que es MC-4')
        self.assertEqual(respuesta.id_respuesta, 'bug-mc-4')
        self.assertIn('corregidos en Java 26.3', respuesta.texto)
        self.assertIn('otras versiones', respuesta.nota)

    def test_creativo_no_promete_duplicacion_en_supervivencia(self):
        respuesta = self.bot.responder('como duplicar cohetes')
        self.assertEqual(respuesta.id_respuesta, 'tecnico-clonar-creativo')
        self.assertIn('no es un método de duplicación en Supervivencia', respuesta.texto)

    def test_versiones_viejas_nuevas_y_snapshot(self):
        for version in ['1.21.2', '26.3', '26.1.1', '24w06a']:
            self.assertTrue(es_version(version))
        self.assertFalse(es_version('Minecraft cualquiera'))
        self.assertFalse(es_version('2026.3'))

    def test_bug_sin_fuente_no_se_aprende_como_respuesta_correcta(self):
        self.bot.version = '1.21.2'
        self.bot.responder('bug desconocido de duplicacion de armadura')
        self.assertFalse(self.bot.marcar_util())


if __name__ == '__main__':
    unittest.main()
