"""Recetas de cuadrícula Java 1.21.1 tomadas de un catálogo estructurado."""
import json
import re
from collections import Counter
from pathlib import Path

from juego import limpio, es_receta

BASE = Path(__file__).resolve().parent / 'catalogo_juego'
FUENTE = 'https://github.com/PrismarineJS/minecraft-data/blob/master/data/pc/1.21.1/recipes.json'


class Recetario:
    def __init__(self):
        self.registros = []
        self.por_nombre = {}
        if not (BASE / 'recipes.json').is_file():
            return
        items = json.loads((BASE / 'items.json').read_text(encoding='utf-8'))
        nombres = json.loads((BASE / 'nombres.json').read_text(encoding='utf-8'))
        recetas = json.loads((BASE / 'recipes.json').read_text(encoding='utf-8'))
        por_id = {i['id']: i for i in items}
        def nombre(identificador):
            item = por_id[identificador]
            return nombres.get(item['name'], {}).get('es_mx', item['displayName'])
        for identificador, opciones in recetas.items():
            item = por_id.get(int(identificador))
            if not item:
                continue
            receta = opciones[0]
            forma = receta.get('inShape')
            ingredientes = [x for fila in forma for x in fila] if forma else receta.get('ingredients', [])
            cantidades = Counter()
            for ingrediente in ingredientes:
                if ingrediente is None:
                    continue
                if type(ingrediente) is int:
                    cantidades[ingrediente] += 1
                elif isinstance(ingrediente, dict):
                    cantidades[ingrediente['id']] += ingrediente.get('count', 1)
                else:
                    cantidades[ingrediente[0]] += 1
            if not cantidades or any(i not in por_id for i in cantidades):
                continue
            resultado = receta['result']
            cantidad = resultado.get('count', 1) if isinstance(resultado, dict) else 1
            nombre_item = nombre(int(identificador))
            texto = f'Una receta de {nombre_item.lower()} en Java 1.21.1 produce {cantidad} unidad(es).\n\nIngredientes:\n'
            texto += '\n'.join(f'- {n} × {nombre(i).lower()}' for i, n in cantidades.items())
            if forma:
                texto += '\n\nCuadrícula (— = vacío):\n'
                texto += '\n'.join(' | '.join('—' if x is None else nombre(x if type(x) is int else x['id'] if isinstance(x, dict) else x[0]).lower() for x in fila) for fila in forma)
            else:
                texto += '\n\nNo requiere una disposición concreta dentro de la cuadrícula.'
            if len(opciones) > 1:
                texto += '\n\nEl catálogo contiene otras variantes; esta es una de las recetas posibles.'
            registro = {'id': 'catalogo-receta-' + item['name'], 'consulta': 'Cómo fabricar ' + nombre_item,
                        'claves': 'receta fabricar craftear ' + item['name'].replace('_', ' ') + ' ' + ' '.join(nombres.get(item['name'], {}).values()),
                        'respuesta': texto, 'intencion': 'fabricar_construir', 'fuentes': [FUENTE],
                        'version': 'Catálogo de recetas de cuadrícula Java 1.21.1. No implica vigencia en otras versiones, ni incluye todas las mejoras de herrería o fundición.'}
            self.registros.append(registro)
            self.por_nombre[item['name']] = registro['id']

    def resolver(self, texto, vocabulario):
        if not es_receta(texto) or re.search(r'\b(?:color|pint\w*|decor\w*)\b', limpio(texto)):
            return None
        consulta = limpio(texto)
        consulta = re.sub(r'\ben (?:la|una) mesa (?:de trabajo|de crafteo|de fabricacion)\b', '', consulta)
        prefijo = re.search(r'\b(?:fabric\w*|crafte\w*|craft\w*|hacer|hago|receta(?: de)?)\b', consulta)
        if prefijo:
            consulta = consulta[prefijo.end():]
        candidatos = []
        for termino, ids in vocabulario.terminos.items():
            match = re.search(r'\b' + re.escape(termino) + r'\b', consulta)
            if match:
                for identificador in ids:
                    if identificador in self.por_nombre and identificador != 'enchanting_table':
                        candidatos.append((match.start(), -len(termino), identificador))
        return self.por_nombre[min(candidatos)[2]] if candidatos else None
