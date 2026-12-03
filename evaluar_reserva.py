"""Reserva inicial. Tras revisar sus fallos también pasa a ser regresión."""
import argparse
import evaluar_conversaciones as evaluador
from evaluar_conversaciones import caso

RESERVA = [
    caso('¿Me dices cómo construir una azada de oro?', 'recetas', ['2 lingotes de oro','2 palos']),
    caso('¿De qué se fabrica un escudo?', 'recetas', ['6 tablones','1 lingote de hierro']),
    caso('¿Cómo hago tijeras?', 'recetas', ['2','hierro']),
    caso('¿Con qué se craftea una puerta de hierro?', 'recetas', ['6','hierro']),
    caso('¿Cuál es la saturación de una patata asada?', 'propiedades', ['6']),
    caso('¿Cuánto alumbra una linterna del mar?', 'propiedades', ['15']),
    caso('¿Qué nivel máximo tiene Irrompibilidad?', 'propiedades', ['3']),
    caso('¿Se pueden apilar 64 huevos?', 'propiedades', ['16']),
    caso('¿Qué es un pistón pegajoso?', 'definiciones', ['piston','bloque']),
    caso('¿Cuántos biomas hay en Bedrock 1.21.1?', 'versiones', estados=['limite_edicion'], fuente=False),
    caso('¿En qué ciudad nació Mozart?', 'alcance', estados=['fuera_de_tema','sin_conocimiento'], fuente=False),
    caso('¿Cómo fabrico una espada de cuarzo?', 'seguridad', estados=['sin_conocimiento','aclaracion_receta'], prohibido=['para fabricar espada de cuarzo necesitas'], fuente=False),
]

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--etiqueta', default='reserva_actual')
    args = parser.parse_args()
    evaluador.PREGUNTAS = RESERVA
    evaluador.DIALOGOS = []
    evaluador.ejecutar(args.etiqueta)
