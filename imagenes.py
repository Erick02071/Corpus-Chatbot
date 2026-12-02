"""Relaciona objetos y criaturas de una respuesta con iconos locales del catálogo."""
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

BASE = Path(__file__).resolve().parent / 'assets' / 'minecraft'
FRASES = {
    'diamond_ore': ['mineral de diamante'], 'golden_apple': ['manzana dorada'],
    'ender_chest': ['cofre de ender', 'enderchest'], 'crafting_table': ['mesa de trabajo', 'crafteo'],
    'enchanting_table': ['mesa de encantamiento', 'mesa de encantamientos'],
    'diamond_pickaxe': ['pico de diamante'], 'iron_pickaxe': ['pico de hierro'],
    'diamond_sword': ['espada de diamante'], 'fireworks': ['cohete', 'cohetes', 'fuegos artificiales'],
    'ender_eye': ['ojo de ender', 'ojos de ender', 'fortaleza', 'fortalezas', 'stronghold'],
    'ender_pearl': ['perla de ender', 'perlas de ender'], 'soul_sand': ['arena de almas'],
    'nether_star': ['estrella del nether'], 'blaze_rod': ['vara de blaze', 'varas de blaze'],
    'water_bucket': ['agua', 'cubo de agua'], 'lava_bucket': ['lava', 'cubo de lava'],
    'snowball': ['nieve', 'bola de nieve'], 'slime_ball': ['bola de slime'],
    'saddle': ['montura', 'silla de montar'],
    'wither_skeleton': ['esqueleto del wither', 'esqueletos del wither'],
}
# Nombre del catálogo -> nombre visible y formas de mencionarlo en español.
ALIAS = {
    'diamond': ('Diamante', 'diamante diamantes'),
    'diamond_ore': ('Mineral de diamante', 'mineral de diamante'),
    'iron_ingot': ('Lingote de hierro', 'hierro lingote de hierro'),
    'gold_ingot': ('Lingote de oro', 'oro lingote de oro'),
    'emerald': ('Esmeralda', 'esmeralda esmeraldas'),
    'coal': ('Carbón', 'carbon'),
    'obsidian': ('Obsidiana', 'obsidiana'),
    'redstone': ('Redstone', 'redstone'),
    'quartz': ('Cuarzo', 'cuarzo'),
    'bread': ('Pan', 'pan hambre comida'),
    'wheat': ('Trigo', 'trigo'),
    'carrot': ('Zanahoria', 'zanahoria zanahorias'),
    'potato': ('Patata', 'patata patatas papa papas'),
    'apple': ('Manzana', 'manzana manzanas'),
    'golden_apple': ('Manzana dorada', 'manzana dorada'),
    'torch': ('Antorcha', 'antorcha antorchas cueva cuevas'),
    'chest': ('Cofre', 'cofre cofres inventario morir muerte objetos'),
    'ender_chest': ('Cofre de Ender', 'cofre de ender enderchest'),
    'furnace': ('Horno', 'horno hornos'),
    'crafting_table': ('Mesa de trabajo', 'mesa de trabajo crafteo'),
    'enchanting_table': ('Mesa de encantamientos', 'mesa de encantamiento mesa de encantamientos'),
    'enchanted_book': ('Libro encantado', 'encantamiento encantamientos reparacion irrompibilidad infinidad'),
    'book': ('Libro', 'libro libros'),
    'bookshelf': ('Librería', 'libreria librerias estanteria estanterias'),
    'anvil': ('Yunque', 'yunque yunques'),
    'experience_bottle': ('Frasco de experiencia', 'experiencia niveles nivel'),
    'shield': ('Escudo', 'escudo escudos'),
    'diamond_pickaxe': ('Pico de diamante', 'pico de diamante'),
    'iron_pickaxe': ('Pico de hierro', 'pico de hierro'),
    'diamond_sword': ('Espada de diamante', 'espada de diamante'),
    'bow': ('Arco', 'arco arcos'),
    'arrow': ('Flecha', 'flecha flechas'),
    'elytra': ('Élitros', 'elitros elytra alas elitras'),
    'fireworks': ('Cohete de fuegos artificiales', 'cohete cohetes fuegos artificiales'),
    'bed': ('Cama', 'cama camas'),
    'hopper': ('Tolva', 'tolva tolvas'),
    'piston': ('Pistón', 'piston pistones'),
    'observer': ('Observador', 'observador observadores'),
    'minecart': ('Vagoneta', 'vagoneta vagonetas'),
    'boat': ('Barca', 'barca barco bote'),
    'compass': ('Brújula', 'brujula orientacion coordenadas'),
    'map': ('Mapa', 'mapa mapas'),
    'ender_eye': ('Ojo de Ender', 'ojo de ender ojos de ender fortaleza fortalezas stronghold'),
    'ender_pearl': ('Perla de Ender', 'perla de ender perlas de ender'),
    'soul_sand': ('Arena de almas', 'arena de almas'),
    'nether_star': ('Estrella del Nether', 'estrella del nether'),
    'nether_wart': ('Verruga del Nether', 'verruga verrugas'),
    'blaze_rod': ('Vara de blaze', 'vara de blaze varas de blaze'),
    'brewing_stand': ('Soporte para pociones', 'pocion pociones alquimia'),
    'beacon': ('Faro', 'faro beacon'),
    'bucket': ('Cubo', 'cubo cubeta'),
    'water_bucket': ('Cubo de agua', 'agua cubo de agua'),
    'lava_bucket': ('Cubo de lava', 'lava cubo de lava'),
    'snowball': ('Bola de nieve', 'nieve bola de nieve'),
    'ice': ('Hielo', 'hielo'),
    'tnt': ('TNT', 'tnt explosion explosiones'),
    'slime_ball': ('Bola de slime', 'bola de slime'),
    'saddle': ('Montura', 'montura silla de montar'),
    'leather': ('Cuero', 'cuero'),
    'wither': ('Wither', 'wither'),
    'wither_skeleton': ('Esqueleto del Wither', 'esqueleto del wither esqueletos del wither'),
    'villager': ('Aldeano', 'aldeano aldeanos villagers'),
    'villager_golem': ('Gólem de hierro', 'golem golems'),
    'ender_dragon': ('Dragón del End', 'dragon dragona enderdragon'),
    'enderman': ('Enderman', 'enderman endermen'),
    'creeper': ('Creeper', 'creeper creepers'),
    'zombie': ('Zombi', 'zombi zombis zombie zombies'),
    'skeleton': ('Esqueleto', 'esqueleto esqueletos'),
    'spider': ('Araña', 'arana aranas'),
    'witch': ('Bruja', 'bruja brujas'),
    'wolf': ('Lobo', 'lobo lobos'),
    'horse': ('Caballo', 'caballo caballos'),
    'sheep': ('Oveja', 'oveja ovejas'),
    'cow': ('Vaca', 'vaca vacas'),
    'pig': ('Cerdo', 'cerdo cerdos'),
    'chicken': ('Pollo', 'pollo pollos gallina gallinas'),
    'ocelot': ('Ocelote', 'ocelote ocelotes'),
    'slime': ('Slime', 'slime slimes'),
}


def simple(texto):
    texto = unicodedata.normalize('NFKD', texto.casefold())
    return re.sub(r'[^a-z0-9]+', ' ', ''.join(c for c in texto if not unicodedata.combining(c))).strip()


@lru_cache(maxsize=1)
def catalogo():
    ruta = BASE / 'catalogo.json'
    return json.loads(ruta.read_text(encoding='utf-8')) if ruta.is_file() else []


@lru_cache(maxsize=1)
def nombres_oficiales():
    ruta = BASE.parent.parent / 'catalogo_juego' / 'nombres.json'
    return json.loads(ruta.read_text(encoding='utf-8')) if ruta.is_file() else {}


def imagenes_de_respuesta(consulta, fila):
    """Una receta resuelta determina el objeto, aunque el contexto cite materiales anteriores."""
    tema = fila['consulta_cubierta']
    if fila['id_respuesta'].startswith(('receta-', 'catalogo-receta-')):
        return imagenes_relacionadas(tema)
    return imagenes_relacionadas(consulta, tema)


def imagenes_relacionadas(consulta, tema='', limite=3):
    """Prioriza la pregunta real; el tema de la respuesta aporta contexto secundario."""
    consulta, tema = simple(consulta), simple(tema)
    encontrados = []
    for imagen in catalogo():
        nombre, alias = ALIAS.get(imagen['id'], (imagen['nombre'], ''))
        # Las frases inglesas se reconocen como unidades; los alias españoles incluyen tokens.
        terminos = {simple(imagen['nombre']), simple(imagen['id'].replace('_', ' '))}
        oficiales = nombres_oficiales().get(imagen['id'], {})
        terminos.update(simple(n) for n in oficiales.values())
        nombre = ALIAS.get(imagen['id'], (oficiales.get('es_mx', imagen['nombre']), ''))[0]
        terminos.update(FRASES.get(imagen['id'], alias.split()))
        terminos.discard('')
        terminos -= {'de', 'del', 'la', 'las', 'los', 'en', 'el', 'con', 'almas', 'hierro' if imagen['id'] != 'iron_ingot' else ''}
        def coincidencia(texto):
            return max((len(t.split()) for t in terminos if re.search(r'\b' + re.escape(t) + r'\b', texto)), default=0)
        puntos = 10 * coincidencia(consulta) + coincidencia(tema)
        ruta = BASE / imagen['archivo']
        if puntos and ruta.is_file():
            encontrados.append((puntos, {**imagen, 'nombre': nombre, 'ruta': ruta}))
    encontrados.sort(key=lambda par: -par[0])
    elegidos = []
    vistos = set()
    for _, imagen in encontrados:
        if imagen['id'] not in vistos:
            vistos.add(imagen['id'])
            elegidos.append(imagen)
        if len(elegidos) == limite:
            break
    return elegidos
