"""Vocabulario del juego, recetas por familias y seguimiento de materiales."""
import json
import re
from pathlib import Path

from reglas_chat import texto_simple

BASE = Path(__file__).resolve().parent
FUENTE_RECETAS = 'https://www.minecraft.net/es-mx/article/taking-inventory-pickaxe'
FUENTE_NETHERITA = 'https://www.minecraft.net/en-us/article/taking-inventory--netherite-ingot'
FUENTE_MEJORA = 'https://www.minecraft.net/en-us/article/trails-tales-update-out-today-java'

ALIAS = {
    'netherita': ['netherita', 'netherite', 'neterita', 'netherita ingot', 'lingote de netherita'],
    'ancient_debris': ['escombros ancestrales', 'escombro ancestral', 'ancient debris', 'escombros antiguos'],
    'netherite_scrap': ['fragmento de netherita', 'fragmentos de netherita', 'netherite scrap'],
    'netherite_upgrade_smithing_template': ['plantilla de mejora de netherita', 'mejora de netherita'],
    'wood': ['madera', 'tablones', 'wood', 'planks'],
    'stone': ['piedra', 'roca', 'adoquin', 'adoquines', 'stone', 'cobblestone'],
    'iron': ['hierro', 'iron', 'lingote de hierro'],
    'gold': ['oro', 'gold', 'lingote de oro'],
    'diamond': ['diamante', 'diamantes', 'diamond', 'diamonds'],
    'copper': ['cobre', 'copper'], 'amethyst': ['amatista', 'amethyst'],
    'pickaxe': ['pico', 'picos', 'pickaxe'], 'sword': ['espada', 'espadas', 'sword'],
    'axe': ['hacha', 'hachas', 'axe'], 'shovel': ['pala', 'palas', 'shovel'],
    'hoe': ['azada', 'azadas', 'hoe'], 'helmet': ['casco', 'cascos', 'helmet'],
    'chestplate': ['pechera', 'peto', 'chestplate'],
    'leggings': ['pantalones', 'grebas', 'leggings'], 'boots': ['botas', 'boots'],
    'leather': ['cuero', 'leather'], 'stick': ['palo', 'palos', 'stick', 'sticks'],
    'crafting_table': ['mesa de trabajo', 'mesa de crafteo', 'crafting table'],
    'smithing_table': ['mesa de herreria', 'smithing table'],
    'enchanting_table': ['mesa de encantamientos', 'mesa de encantamiento'],
    'furnace': ['horno', 'hornos'], 'chest': ['cofre', 'cofres'],
    'torch': ['antorcha', 'antorchas'], 'shield': ['escudo', 'escudos'],
    'bed': ['cama', 'camas'],
    'bow': ['arco', 'arcos'], 'crossbow': ['ballesta', 'ballestas'],
    'trident': ['tridente', 'tridentes'], 'mace': ['maza', 'mazas'],
    'elytra': ['elitros', 'elytra', 'elitras'], 'lapis_lazuli': ['lapislazuli', 'lapis lazuli'],
    'emerald': ['esmeralda', 'esmeraldas'], 'quartz': ['cuarzo'],
    'coal': ['carbon'], 'charcoal': ['carbon vegetal'], 'redstone': ['redstone'],
    'baked_potato': ['patata asada', 'papa asada', 'patata horneada', 'papa cocida'],
    'sea_lantern': ['linterna del mar', 'linterna marina', 'lampara del mar'],
    'obsidian': ['obsidiana'], 'crying_obsidian': ['obsidiana llorosa'],
    'deepslate': ['pizarra profunda', 'deepslate'], 'tuff': ['toba', 'tuff'],
    'calcite': ['calcita'], 'basalt': ['basalto'], 'blackstone': ['piedra negra'],
    'netherrack': ['netherrack', 'infiedra'], 'soul_sand': ['arena de almas'],
    'soul_soil': ['tierra de almas'], 'glowstone': ['piedra luminosa'],
    'end_stone': ['piedra del end'], 'purpur_block': ['purpur'],
    'glass': ['cristal', 'vidrio'], 'sand': ['arena'], 'gravel': ['grava'],
    'dirt': ['tierra'], 'grass_block': ['cesped'], 'clay': ['arcilla'],
    'terracotta': ['terracota'], 'concrete': ['hormigon'], 'wool': ['lana'],
    'oak': ['roble'], 'spruce': ['abeto'], 'birch': ['abedul'], 'jungle': ['jungla'],
    'acacia': ['acacia'], 'dark_oak': ['roble oscuro'], 'mangrove': ['mangle', 'manglar'],
    'cherry': ['cerezo'], 'bamboo': ['bambu'], 'crimson': ['carmesi'],
    'warped': ['distorsionado'], 'pale_oak': ['roble palido'],
    'villager': ['aldeano', 'aldeanos'], 'zombie': ['zombi', 'zombis', 'zombie'],
    'skeleton': ['esqueleto', 'esqueletos'], 'creeper': ['creeper', 'creepers'],
    'spider': ['arana', 'aranas'], 'enderman': ['enderman', 'endermen'],
    'wither': ['wither'], 'ender_dragon': ['dragon del end', 'ender dragon'],
    'warden': ['warden', 'vigilante'], 'allay': ['allay'], 'sniffer': ['sniffer', 'olfateador'],
    'breeze': ['breeze', 'brisa'], 'bogged': ['bogged', 'empantanado'],
    'armadillo': ['armadillo'], 'camel': ['camello'], 'frog': ['rana', 'ranas'],
    'tadpole': ['renacuajo'], 'axolotl': ['ajolote', 'axolote', 'axolotl'],
    'goat': ['cabra'], 'glow_squid': ['calamar luminoso'], 'squid': ['calamar'],
    'piglin': ['piglin', 'piglins'], 'hoglin': ['hoglin'], 'zoglin': ['zoglin'],
    'strider': ['strider', 'lavagante'], 'ghast': ['ghast'], 'blaze': ['blaze'],
    'shulker': ['shulker'], 'silverfish': ['lepisma'], 'endermite': ['endermite'],
    'phantom': ['phantom', 'fantasma'], 'drowned': ['ahogado'], 'husk': ['husk', 'zombi momificado'],
    'pillager': ['saqueador', 'saqueadores'], 'ravager': ['devastador'],
    'evoker': ['evocador'], 'vindicator': ['vindicador'], 'witch': ['bruja'],
    'guardian': ['guardian'], 'elder_guardian': ['guardian anciano'],
    'wolf': ['lobo', 'lobos'], 'cat': ['gato', 'gatos'], 'ocelot': ['ocelote'],
    'fox': ['zorro'], 'bee': ['abeja', 'abejas'], 'bat': ['murcielago'],
    'cow': ['vaca', 'vacas'], 'pig': ['cerdo', 'cerdos'], 'sheep': ['oveja', 'ovejas'],
    'chicken': ['pollo', 'gallina'], 'horse': ['caballo', 'caballos'], 'donkey': ['burro'],
    'mule': ['mula'], 'llama': ['llama'], 'rabbit': ['conejo'], 'parrot': ['loro'],
    'turtle': ['tortuga', 'tortugas'], 'dolphin': ['delfin'], 'panda': ['panda'],
    'polar_bear': ['oso polar'], 'slime': ['slime'], 'magma_cube': ['cubo de magma'],
    'sculk': ['sculk'], 'sculk_sensor': ['sensor de sculk'], 'sculk_shrieker': ['chillador de sculk'],
    'trial_spawner': ['generador de pruebas'], 'vault': ['boveda'], 'trial_key': ['llave de pruebas'],
    'wind_charge': ['carga de viento'], 'heavy_core': ['nucleo pesado'],
    'resin': ['resina'], 'creaking': ['crujidor', 'creaking'],
}


def limpio(texto):
    return re.sub(r'[^a-z0-9]+', ' ', texto_simple(texto)).strip()


class Vocabulario:
    def __init__(self):
        self.terminos = {}
        for identificador, formas in ALIAS.items():
            for forma in [identificador.replace('_', ' '), *formas]:
                self.terminos.setdefault(limpio(forma), set()).add(identificador)
        archivo = BASE / 'assets' / 'minecraft' / 'catalogo.json'
        if archivo.is_file():
            for dato in json.loads(archivo.read_text(encoding='utf-8')):
                for forma in [dato['id'].replace('_', ' '), dato['nombre']]:
                    self.terminos.setdefault(limpio(forma), set()).add(dato['id'])
        archivo = BASE / 'catalogo_juego' / 'entities.json'
        if archivo.is_file():
            for dato in json.loads(archivo.read_text(encoding='utf-8')):
                for forma in [dato['name'].replace('_', ' '), dato.get('displayName', '')]:
                    if forma:
                        self.terminos.setdefault(limpio(forma), set()).add(dato['name'])
        archivo = BASE / 'catalogo_juego' / 'nombres.json'
        if archivo.is_file():
            for identificador, nombres in json.loads(archivo.read_text(encoding='utf-8')).items():
                for forma in [identificador.replace('_', ' '), *nombres.values()]:
                    self.terminos.setdefault(limpio(forma), set()).add(identificador)
        self.max_palabras = max(map(lambda t: len(t.split()), self.terminos), default=1)
        archivo = BASE / 'fuentes_ampliadas' / 'titulos_busqueda.json'
        if archivo.is_file():
            for titulo in json.loads(archivo.read_text(encoding='utf-8')):
                if len(titulo.split()) <= 4:
                    self.terminos.setdefault(limpio(titulo), set()).add('wiki:' + titulo)
        self.max_palabras = max(map(lambda t: len(t.split()), self.terminos), default=1)
        archivo = BASE / 'fuentes_ampliadas' / 'nombres.json'
        if archivo.is_file():
            for identificador, nombre in json.loads(archivo.read_text(encoding='utf-8')).items():
                self.terminos.setdefault(limpio(nombre), set()).add(identificador)
                self.terminos.setdefault(limpio(identificador.replace('_', ' ')), set()).add(identificador)
        self.max_palabras = max(map(lambda t: len(t.split()), self.terminos), default=1)

    def reconocer(self, texto):
        palabras = limpio(texto).split()
        encontrados = set()
        i = 0
        while i < len(palabras):
            for n in range(min(self.max_palabras, len(palabras) - i), 0, -1):
                termino = ' '.join(palabras[i:i + n])
                alternativas = [termino]
                if n > 1 and palabras[i].endswith('s'):
                    alternativas.append(' '.join([palabras[i][:-1], *palabras[i+1:i+n]]))
                if n == 1 and termino.endswith('s'):
                    alternativas.extend([termino[:-1], termino[:-2] if termino.endswith('es') else termino])
                ids = next((self.terminos[t] for t in alternativas if t in self.terminos), None)
                if ids:
                    encontrados.update(ids)
                    i += n
                    break
            else:
                i += 1
        return encontrados - {'wiki:Minecraft'}


MATERIALES = {'wood': ('madera', 'tablones'), 'stone': ('piedra', 'adoquines'),
              'iron': ('hierro', 'lingotes de hierro'), 'gold': ('oro', 'lingotes de oro'),
              'diamond': ('diamante', 'diamantes'), 'leather': ('cuero', 'cuero'),
              'copper': ('cobre', 'lingotes de cobre'),
              'netherita': ('netherita', 'netherita')}
HERRAMIENTAS = {
    'pickaxe': ('pico', ('MMM', ' P ', ' P ')),
    'sword': ('espada', (' M ', ' M ', ' P ')),
    'axe': ('hacha', ('MM ', 'MP ', ' P ')),
    'shovel': ('pala', (' M ', ' P ', ' P ')),
    'hoe': ('azada', ('MM ', ' P ', ' P ')),
    'helmet': ('casco', ('MMM', 'M M', '   ')),
    'chestplate': ('pechera', ('M M', 'MMM', 'MMM')),
    'leggings': ('pantalones', ('MMM', 'M M', 'M M')),
    'boots': ('botas', ('   ', 'M M', 'M M')),
}

RECETAS_ADICIONALES = {
    'chest': ('cofre', '8 tablones', 'TTT / T—T / TTT (T = tablón)'),
    'furnace': ('horno', '8 adoquines', 'AAA / A—A / AAA (A = adoquín)'),
    'crafting_table': ('mesa de trabajo', '4 tablones', 'TT / TT (T = tablón; cuadrícula de 2 × 2)'),
    'smithing_table': ('mesa de herrería', '2 lingotes de hierro y 4 tablones', 'HH / TT / TT (H = hierro, T = tablón)'),
    'stick': ('palos', '2 tablones para obtener 4 palos', 'T / T (dos tablones, uno encima del otro)'),
    'torch': ('antorchas', '1 carbón o carbón vegetal y 1 palo para obtener 4 antorchas', 'C / P (C = carbón, P = palo)'),
    'shield': ('escudo', '6 tablones y 1 lingote de hierro', 'THT / TTT / —T— (T = tablón, H = hierro)'),
    'bed': ('cama', '3 bloques de lana del mismo color y 3 tablones', 'LLL / TTT (L = lana, T = tablón)'),
}


def es_receta(texto):
    texto = limpio(texto)
    if re.match(r'^(?:que hace|para que sirve|que es|que son|como funciona)\b', texto):
        return False
    if re.search(r'\b(?:crafte\w*|craft\w*|fabric\w*|recetas?|ingredientes?|elabor\w*)\b', texto):
        return True
    if re.search(r'\b(?:crear|preparar|preparo|creo|mejorar|mejoro|paso|pasar)\b', texto) and not re.search(r'\b(?:pocion|cultivo|granja)\b', texto):
        return True
    if 'nether' in texto and re.search(r'\bmejor\w*\b', texto):
        return True
    if re.search(r'\bnecesit\w*\b', texto) and objeto_material(texto)[0]:
        return True
    return bool(re.search(r'\b(?:hacer|hago|hace|constru\w*)\b', texto) and not re.search(r'\bpara (?:que|minar|encontrar|romper|conseguir)\b', texto))


def es_fragmento_material(texto):
    texto = limpio(texto)
    texto = re.sub(r'^(?:(?:y|ahora|mejor)\s+)?(?:(?:un|una|uno)\s+)?', '', texto)
    if len(texto.split()) > 8 or texto.startswith(('de que', 'de donde')):
        return False
    formas = [limpio(x) for m in MATERIALES for x in ALIAS[m]]
    patron = r'(?:(?:de|del|el material es(?: de)?|material(?: de)?|uno de)\s+)?(?:' + '|'.join(map(re.escape, formas)) + r')'
    return bool(re.fullmatch(patron, texto))


def objeto_material(texto):
    texto = limpio(texto)
    objetos, materiales = [], []
    for objeto in HERRAMIENTAS:
        for alias in ALIAS[objeto]:
            objetos.extend((m.start(), objeto) for m in re.finditer(r'\b' + re.escape(alias) + r'\b', texto))
    for material in MATERIALES:
        for alias in ALIAS[material]:
            materiales.extend((m.start(), material) for m in re.finditer(r'\b' + re.escape(alias) + r'\b', texto))
    return (max(objetos)[1] if objetos else '', max(materiales)[1] if materiales else '')


def conocimientos():
    datos = []
    for objeto, (nombre, patron) in HERRAMIENTAS.items():
        materiales = ('iron', 'gold', 'diamond', 'leather') if objeto in {'helmet', 'chestplate', 'leggings', 'boots'} else ('wood', 'stone', 'iron', 'gold', 'diamond')
        for material in materiales:
            etiqueta, ingrediente = MATERIALES[material]
            cantidad = ''.join(patron).count('M')
            palos = ''.join(patron).count('P')
            if cantidad == 1:
                ingrediente = {'lingotes de hierro':'lingote de hierro', 'lingotes de oro':'lingote de oro', 'adoquines':'adoquín', 'diamantes':'diamante', 'tablones':'tablón'}.get(ingrediente, ingrediente)
            texto = f'Para fabricar {nombre} de {etiqueta} necesitas {cantidad} {ingrediente}'
            texto += f" y {palos} {'palo' if palos == 1 else 'palos'}." if palos else '.'
            texto += '\n\nColócalos en una mesa de trabajo (M = material, P = palo, — = vacío):\n'
            texto += '\n'.join(' | '.join(c if c != ' ' else '—' for c in fila) for fila in patron)
            datos.append({'id': f'receta-{objeto}-{material}', 'consulta': f'Cómo fabricar {nombre} de {etiqueta}',
                          'claves': f'fabricar craftear receta {nombre} {etiqueta}', 'respuesta': texto,
                          'intencion': 'fabricar_construir', 'fuentes': [FUENTE_RECETAS if objeto == 'pickaxe' else 'https://minecraft.wiki/w/' + objeto.title() + '#Crafting'],
                          'version': 'Patrones tradicionales de fabricación de herramientas y armaduras en Java; no cubre materiales nuevos.'})
        actual = f'Para obtener {nombre} de netherita desde Java 1.20, usa una mesa de herrería con una plantilla de mejora de netherita, {nombre} de diamante y un lingote de netherita. La mejora consume la plantilla. Se obtiene mejorando el equipo de diamante, no mediante una receta de cuadrícula.'
        antigua = f'En Java 1.16 a 1.19.4, mejora {nombre} de diamante con un lingote de netherita en una mesa de herrería. En esas versiones no se usa plantilla. Desde Java 1.20 también necesitas la plantilla de mejora de netherita.'
        for sufijo, texto in [('', actual), ('-anterior', antigua)]:
            datos.append({'id': f'receta-{objeto}-netherita{sufijo}', 'consulta': f'Cómo fabricar {nombre} de netherita {sufijo}',
                          'claves': f'craftear mejorar {nombre} netherita diamante plantilla herreria', 'respuesta': texto,
                          'intencion': 'fabricar_construir', 'fuentes': [FUENTE_MEJORA, FUENTE_NETHERITA],
                          'version': 'Netherita: incorporada en Java 1.16; cambio de herrería y plantilla en Java 1.20.'})
    for objeto, (nombre, ingredientes, colocacion) in RECETAS_ADICIONALES.items():
        datos.append({'id': f'receta-{objeto}', 'consulta': f'Cómo fabricar {nombre}',
                      'claves': 'fabricar craftear receta ' + nombre,
                      'respuesta': f'Para fabricar {nombre} necesitas {ingredientes}.\n\nColocación: {colocacion}.',
                      'intencion': 'fabricar_construir',
                      'fuentes': ['https://minecraft.wiki/w/' + objeto.title() + '#Crafting'],
                      'version': 'Receta tradicional de fabricación en Java; usa los ingredientes indicados.'})
    datos.append({'id': 'material-netherita', 'consulta': 'Qué es la netherita y cómo consigo un lingote',
                  'claves': 'netherita netherite lingote fragmentos oro material',
                  'respuesta': 'La netherita es un material para mejorar equipo de diamante. Un lingote se obtiene combinando cuatro fragmentos de netherita con cuatro lingotes de oro. Las mejoras se hacen en una mesa de herrería; desde Java 1.20 también requieren una plantilla de mejora de netherita.',
                  'intencion': 'minar_recursos', 'fuentes': [FUENTE_NETHERITA, FUENTE_MEJORA],
                  'version': 'Java: netherita desde 1.16; plantilla de mejora desde 1.20.'})
    return datos


def resolver_receta(texto, version='', vocabulario=None):
    if not es_receta(texto):
        return None
    if re.search(r'\b(?:color|rojo|azul|pint\w*|decor\w*)\b', limpio(texto)):
        return None
    texto = re.sub(r'\ben (?:la|una) mesa (?:de trabajo|de crafteo|de fabricacion)\b', '', limpio(texto))
    objeto, material = objeto_material(texto)
    if not objeto:
        reconocidos = (vocabulario or Vocabulario()).reconocer(texto)
        for identificador in RECETAS_ADICIONALES:
            if identificador in reconocidos:
                permitidos = {'furnace': {'stone'}, 'smithing_table': {'iron', 'wood'}, 'shield': {'iron', 'wood'}}.get(identificador, {'wood'})
                if material and material not in permitidos:
                    return {'aclaracion': 'No tengo una receta verificada de ese objeto con el material que indicas. ¿Puedes confirmar el nombre y tu versión de Java?'}
                return {'id': f'receta-{identificador}'}
        if material == 'netherita' and not re.search(r'\b(?:fragmentos?|escombros?)\b', limpio(texto)):
            return {'id': 'material-netherita'}
        return None
    if not material:
        opciones = 'hierro, oro, diamante o cuero' if objeto in {'helmet', 'chestplate', 'leggings', 'boots'} else 'madera, piedra, hierro, oro o diamante'
        return {'aclaracion': f'¿De qué material quieres fabricar {HERRAMIENTAS[objeto][0]}? Puede ser de {opciones}; la netherita se obtiene mejorando equipo de diamante.'}
    if material == 'netherita':
        partes = re.fullmatch(r'1\.(\d+)(?:\.(\d+))?', version)
        if partes and int(partes[1]) < 16:
            return {'aclaracion': 'La netherita se incorporó en Java 1.16. Tu versión indicada es anterior y no incluye ese material.'}
        sufijo = '-anterior' if partes and int(partes[1]) < 20 else ''
        return {'id': f'receta-{objeto}-netherita{sufijo}'}
    return {'id': f'receta-{objeto}-{material}'}
