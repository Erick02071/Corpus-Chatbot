"""Prueba límites del modo generativo sin depender de un modelo descargado."""
import json
import unittest
from unittest.mock import MagicMock

from chatbot import Chatbot
from ia_local import ModeloLocal


class PruebasIALocal(unittest.TestCase):
    def test_seguimiento_recupera_la_fuente_del_dato_especifico(self):
        modelo = MagicMock()
        modelo.responder.return_value = {'minecraft':True, 'respuesta':'La oscuridad no impide que el Warden te detecte.', 'fuentes':['mundo-warden-evitar']}
        bot = Chatbot(ruta_memoria=':memory:', modelo_local=modelo)
        try:
            bot.responder('¿Qué es el Warden?')
            resultado = bot.responder('¿Y si me quedo a oscuras?')
            self.assertEqual(resultado.id_respuesta, 'mundo-warden-evitar')
            self.assertEqual(resultado.estado, 'dato_enciclopedia')
            modelo.responder.assert_not_called()
            self.assertTrue(resultado.fuentes)
        finally:
            bot.memoria.conexion.close()

    def test_cliente_solo_loopback_y_descarta_citas_inventadas(self):
        modelo = ModeloLocal('qwen3:1.7b')
        respuesta = MagicMock()
        respuesta.__enter__.return_value.read.return_value = json.dumps({'message': {'content': json.dumps({
            'minecraft': True, 'respuesta': 'Una respuesta.', 'fuentes': ['real', 'inventada']})}}).encode()
        modelo.opener = MagicMock()
        modelo.opener.open.return_value = respuesta
        resultado = modelo.responder('Minecraft', [], [{'id': 'real'}], '')
        self.assertEqual(resultado['fuentes'], ['real'])
        peticion = modelo.opener.open.call_args.args[0]
        self.assertEqual(peticion.full_url, 'http://127.0.0.1:11434/api/chat')
        self.assertFalse(json.loads(peticion.data)['stream'])
        with self.assertRaises(ValueError):
            ModeloLocal('modelo:cloud')

    def test_se_conserva_historial_y_se_identifica_respuesta_generada(self):
        modelo = MagicMock()
        modelo.responder.return_value = {'minecraft': True, 'respuesta': 'El Warden es una criatura de Minecraft.', 'fuentes': ['mundo-warden']}
        bot = Chatbot(ruta_memoria=':memory:', modelo_local=modelo)
        try:
            bot.responder('que es el warden')
            resultado = bot.responder('y donde aparece')
            self.assertEqual(resultado.origen, 'modelo_local')
            self.assertTrue(resultado.fuentes)
            self.assertIn('referencias del corpus', resultado.nota)
            historial = modelo.responder.call_args.args[1]
            self.assertEqual(historial[0]['pregunta'], 'que es el warden')
        finally:
            bot.memoria.conexion.close()

    def test_receta_verificada_no_se_reescribe_y_tema_ajeno_se_rechaza(self):
        modelo = MagicMock()
        bot = Chatbot(ruta_memoria=':memory:', modelo_local=modelo)
        try:
            receta = bot.responder('como crafteo un pico de netherita')
            self.assertEqual(receta.id_respuesta, 'receta-pickaxe-netherita')
            ajeno = bot.responder('cual es la capital de Francia')
            self.assertEqual(ajeno.estado, 'fuera_de_tema')
            modelo.responder.assert_not_called()
        finally:
            bot.memoria.conexion.close()

    def test_modelo_puede_rechazar_tema_nuevo_y_error_no_borra_turno(self):
        modelo = MagicMock()
        modelo.responder.return_value = {'minecraft': False, 'respuesta': 'Fuera de tema.', 'fuentes': []}
        bot = Chatbot(ruta_memoria=':memory:', modelo_local=modelo)
        try:
            self.assertEqual(bot.responder('cual es la capital de Francia').estado, 'fuera_de_tema')
            modelo.responder.side_effect = OSError('sin servicio local')
            resultado = bot.responder('explicame con detalle el warden')
            self.assertIn('modelo local no respondió', resultado.nota)
            self.assertEqual(len(bot.memoria.turnos(bot.chat)), 2)
        finally:
            bot.memoria.conexion.close()

    def test_no_publica_respuesta_sin_fuente_valida(self):
        modelo = MagicMock()
        modelo.responder.return_value = {'minecraft': True, 'respuesta': 'El Warden vive en Marte.', 'fuentes': ['inventada']}
        bot = Chatbot(ruta_memoria=':memory:', modelo_local=modelo)
        try:
            resultado = bot.responder('explicame con detalle el warden')
            self.assertEqual(resultado.estado, 'sin_conocimiento')
            self.assertNotIn('Marte', resultado.texto)
        finally:
            bot.memoria.conexion.close()

    def test_modelo_no_expulsa_un_termino_reconocido_del_juego(self):
        modelo = MagicMock()
        modelo.responder.return_value = {'minecraft': False, 'respuesta': 'Ajeno.', 'fuentes': []}
        bot = Chatbot(ruta_memoria=':memory:', modelo_local=modelo)
        try:
            resultado = bot.responder('explicame con detalle el warden')
            modelo.responder.assert_called_once()
            self.assertNotEqual(resultado.estado, 'fuera_de_tema')
            self.assertIn('clasificó incorrectamente', resultado.nota)
        finally:
            bot.memoria.conexion.close()


if __name__ == '__main__':
    unittest.main()
