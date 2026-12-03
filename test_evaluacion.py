"""Evita que el evaluador acepte 0.6 como si fuera 6."""
import unittest
from chatbot import Resultado
from evaluar_conversaciones import caso, comprobar


class PruebasCriterios(unittest.TestCase):
    def test_valores_numericos_completos(self):
        criterio = caso('saturación', 'propiedades', ['6'], fuente=False)
        self.assertTrue(comprobar(criterio, Resultado('Saturación: 0.6'), None))
        self.assertFalse(comprobar(criterio, Resultado('Saturación: 6.0'), None))
        self.assertFalse(comprobar(criterio, Resultado('Saturación: 6.'), None))
        self.assertTrue(comprobar(criterio, Resultado('Java 1.6.1'), None))
