"""Pruebas de desarrollo con preguntas redactadas fuera del corpus original."""
import json
from pathlib import Path

from chatbot import Chatbot

BASE = Path(__file__).resolve().parent
CASOS = [
    ('Como ago para bolar con elitras', ['341312'], ''),
    ('Quiero volar con las alas', ['341312'], ''),
    ('No me deja plantar semillas', ['353325'], ''),
    ('Mis aldeanos no tienen bebés', ['394920', '380740', '418934', 'base-aldeanos'], ''),
    ('Quiero quitar un enchant de mi espada', ['354611', '354002'], ''),
    ('Se me acabaron las ofertas del aldeano', ['397719', '382821', '412690'], ''),
    ('El portal me manda al lugar equivocado', ['371929', '327124', '368833', '347716'], ''),
    ('Como hago un escudo de color rojo', ['331733'], ''),
    ('Como le pongo armadura a mi caballo', ['344627'], ''),
    ('Como hago para que dos peces tengan crías', ['409542', '345383'], ''),
    ('Tengo dos tortugas pero no ponen huevos', ['334483', '348596'], ''),
    ('Donde saco cuero sin matar vacas', ['367472'], ''),
    ('Como consigo lapis lazuli', ['331418', 'base-lapislazuli'], ''),
    ('Por qué se asusta el creeper con mi gato', ['345874'], ''),
    ('Los zombies no convierten a mis aldeanos', ['409568'], ''),
    ('Qué comen los aldeanos para reproducirse', ['418934', '394920', '380740', 'base-aldeanos'], ''),
    ('Quiero ver las coordenadas en pantalla', ['387312', '371962', 'base-coordenadas'], ''),
    ('Mi espada con infinito no gasta flechas', [], 'rechazo'),
    ('Como hago para que no entren endermen a mi casa', ['382823'], ''),
    ('Cómo recuperar una mesa de encantamientos con un pico', ['348702'], ''),
    ('Como consigo una mesa de encantamientos', ['base-mesa'], ''),
    ('comida', ['base-pan'], ''),
    ('aldeanos', [], 'aclaracion_general'),
    ('portal', [], 'aclaracion_general'),
    ('', [], 'aclaracion_general'),
    ('Cómo hago un portal al cielo', [], 'limite_edicion'),
    ('Necesito una granja de hierro en Bedrock', [], 'limite_edicion'),
    ('Quiero mods para conseguir diamantes', [], 'limite_edicion'),
    ('Cuál es la capital de Francia', [], 'rechazo'),
    ('Necesito diamantes para un anillo', [], 'fuera_de_tema'),
]


def main():
    bot = Chatbot(ruta_memoria=':memory:')
    detalles = []
    for pregunta, permitidos, esperado in CASOS:
        bot.reiniciar()
        resultado = bot.responder(pregunta)
        recuperados = []
        if resultado.id_respuesta:
            recuperados.append(resultado.id_respuesta.removeprefix('respuesta-'))
        if permitidos:
            cumple = bool(set(recuperados) & set(permitidos))
        elif esperado == 'rechazo':
            cumple = not recuperados and resultado.estado in {'fuera_de_tema', 'sin_conocimiento'}
        elif esperado == 'aclaracion_general':
            cumple = not recuperados and ('?' in resultado.texto or '¿' in resultado.texto or not pregunta)
        else:
            cumple = resultado.estado == esperado
        detalles.append({
            'pregunta': pregunta, 'candidatos_esperados': permitidos,
            'comportamiento_esperado': esperado, 'candidatos_obtenidos': recuperados,
            'estado_obtenido': resultado.estado, 'cumple': cumple,
        })
    resumen = {
        'tipo': 'evaluacion_de_desarrollo', 'casos': len(detalles),
        'cumplen': sum(d['cumple'] for d in detalles),
        'limitacion': 'Preguntas redactadas por el asistente y usadas para ajustar el motor. No representan exactitud en una prueba independiente ni verifican las mecánicas de Minecraft.',
        'criterio_recuperacion': 'La respuesta directa debe tener un identificador esperado; las otras consultas deben activar la aclaración o salida de alcance prevista. No se muestran opciones.',
        'detalles': detalles,
    }
    (BASE / 'evaluacion_desarrollo.json').write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"Cumplen el criterio: {resumen['cumplen']}/{resumen['casos']}")
    for detalle in detalles:
        if not detalle['cumple']:
            print('REVISAR:', detalle['pregunta'], detalle['candidatos_obtenidos'], detalle['estado_obtenido'])


if __name__ == '__main__':
    main()
