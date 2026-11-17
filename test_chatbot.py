"""Pruebas de recuperación y seguimiento con consultas del usuario."""
import unittest

from chatbot import Chatbot


class PruebasChatbot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bot = Chatbot()

    def setUp(self):
        self.bot.reiniciar()

    def test_peces_no_devuelve_cria_de_aldeanos(self):
        respuesta = self.bot.responder('¿Cómo reproduzco peces?')
        self.assertIn('peces', respuesta.texto.lower())
        self.assertNotIn('camas', respuesta.texto.lower())

    def test_sinonimo_criar_aldeanos(self):
        respuesta = self.bot.responder('Como criar aldeanos')
        self.assertEqual(respuesta.intencion, 'gestionar_granjas')
        self.assertIn('camas', respuesta.texto.lower())

    def test_preguntas_fuera_del_tema(self):
        for consulta in ('como hacer una pizza', 'Quiero comprar una laptop', 'precio del dolar'):
            with self.subTest(consulta=consulta):
                respuesta = self.bot.responder(consulta)
                self.assertFalse(respuesta.id_respuesta)
                self.assertFalse(respuesta.opciones)
                self.assertIn('No encuentro', respuesta.texto)

    def test_no_cruza_diamantes_con_bastiones(self):
        respuesta = self.bot.responder('¿Dónde encuentro diamantes?')
        self.assertTrue(respuesta.opciones)
        self.assertTrue(all('diamant' in opcion for opcion in respuesta.opciones))
        elegida = self.bot.responder('2')
        self.assertTrue(elegida.fuente)
        self.assertEqual(elegida.intencion, 'buscar_diamantes')

    def test_seguimiento_no_repite_la_misma_pregunta(self):
        primera = self.bot.responder('Como criar aldeanos')
        siguiente = self.bot.responder('1.21.2')
        self.assertNotEqual(primera.texto, siguiente.texto)
        self.assertEqual(siguiente.estado, 'sin_solucion_de_seguimiento')

    def test_nueva_pregunta_cambia_el_tema(self):
        self.bot.responder('Como criar aldeanos')
        respuesta = self.bot.responder('¿Cómo vuelo con elytra?')
        self.assertIn('planeo', respuesta.texto)

    def test_nueva_pregunta_con_version_no_mezcla_temas(self):
        self.bot.responder('Como criar aldeanos')
        respuesta = self.bot.responder('¿Cómo vuelo con elytra en Java 1.21.2?')
        if respuesta.opciones:
            self.assertTrue(all('litros' in o.lower() for o in respuesta.opciones))
        else:
            self.assertEqual(respuesta.intencion, 'explorar_mundo')
            self.assertNotIn('aldeanos', respuesta.texto)

    def test_version_incompatible_pide_verificacion(self):
        self.bot.version = '1.21.2'
        respuesta = self.bot.responder('Mi caballo no atraviesa el portal del Nether en Minecraft 1.14.4.')
        # La versión de la propia pregunta es la que debe prevalecer.
        self.assertEqual(self.bot.version, '1.14.4')
        self.bot.version = '1.21.2'
        respuesta = self.bot.responder('Mi caballo no atraviesa el portal del Nether.')
        self.assertEqual(respuesta.estado, 'version_sin_verificar')
        self.assertNotIn('empujarlo', respuesta.texto)

    def test_no_ofrece_el_borrador_como_respuesta(self):
        self.assertFalse(any(r['estado_revision'] == 'borrador_con_fuente' for r in self.bot.filas))

    def test_tema_generico_pide_accion(self):
        respuesta = self.bot.responder('comida')
        self.assertFalse(respuesta.id_respuesta)
        self.assertIn('problema concreto', respuesta.texto)

    def test_alias_y_errores_frecuentes(self):
        for consulta in ('Quiero volar con las alas', 'Como ago para bolar con elitras'):
            with self.subTest(consulta=consulta):
                respuesta = self.bot.responder(consulta)
                self.assertIn('planeo', respuesta.texto)
        self.bot.reiniciar()
        respuesta = self.bot.responder('Como consigo lapis lazuli')
        self.assertIn('lapislázuli', respuesta.texto)

    def test_accion_quitar_no_devuelve_agregar_encantamientos(self):
        respuesta = self.bot.responder('Quiero quitar un enchant de mi espada')
        self.assertEqual(respuesta.id_respuesta, 'respuesta-354611')

    def test_relacion_gato_creeper(self):
        respuesta = self.bot.responder('Por qué se asusta el creeper con mi gato')
        self.assertEqual(respuesta.id_respuesta, 'respuesta-345874')

    def test_fuera_del_alcance_explicito(self):
        for consulta in ('Necesito una granja de hierro en Bedrock',
                         'Quiero mods para conseguir diamantes',
                         'Necesito diamantes para un anillo',
                         'Cómo hago un portal al cielo'):
            with self.subTest(consulta=consulta):
                respuesta = self.bot.responder(consulta)
                self.assertEqual(respuesta.estado, 'fuera_de_alcance')
                self.assertFalse(respuesta.id_respuesta)

    def test_distingue_fabricar_de_recoger_mesa(self):
        respuesta = self.bot.responder('Como consigo una mesa de encantamientos')
        self.assertEqual(respuesta.estado, 'aclaracion_accion')
        self.assertFalse(respuesta.id_respuesta)

    def test_no_responde_a_combinacion_no_documentada(self):
        respuesta = self.bot.responder('Mi espada con infinito no gasta flechas')
        self.assertFalse(respuesta.id_respuesta)
        self.assertFalse(respuesta.opciones)


if __name__ == '__main__':
    unittest.main()
