"""Consulta directa de propiedades y artículos identificados sin generación."""
import json
import re
from pathlib import Path

from reglas_chat import texto_simple

BASE = Path(__file__).parent / 'fuentes_ampliadas'


class Enciclopedia:
    def __init__(self):
        self.registros = []
        for nombre in ['registros_datos.json', 'registros_wiki.json', 'registros_oficiales.json']:
            ruta = BASE / nombre
            if ruta.is_file():
                self.registros += json.loads(ruta.read_text(encoding='utf-8'))
        self.ids = {r['id'] for r in self.registros}
        self.introducciones = {}
        self.fragmentos = []
        for r in self.registros:
            if r.get('titulo_wiki') and r['consulta'].endswith('— Introducción'):
                self.introducciones.setdefault(texto_simple(r['titulo_wiki']), r['id'])
            if r.get('titulo_wiki'):
                self.fragmentos.append((r, self.palabras(r['respuesta'])))

    @staticmethod
    def palabras(texto):
        vacias = set('como cual cuales cuanto cuantos donde cuando porque para sirve puede pueden puedo hacer hago que del una unas unos los las este esta esto sobre tengo tiene tienen mundo minecraft'.split())
        return {p[:5] if len(p) >= 7 else p for p in re.findall(r'[a-z]+', texto_simple(texto)) if len(p) >= 4 and p not in vacias}

    def buscar_fragmento(self, consulta):
        """Rescate extractivo: exige tema explícito y coincidencia de varias palabras."""
        texto = texto_simple(consulta)
        palabras = self.palabras(consulta)
        if len(palabras) < 3:
            return None
        candidatos = []
        for registro, contenido in self.fragmentos:
            titulo = texto_simple(registro['titulo_wiki'])
            if not re.search(r'\b' + re.escape(titulo) + r'\b', texto):
                continue
            cobertura = len(palabras & contenido) / len(palabras)
            if cobertura >= 0.8 and len(palabras & contenido) >= 3:
                candidatos.append((cobertura, -len(registro['respuesta']), registro['id']))
        return max(candidatos)[2] if candidatos else None

    def resolver(self, consulta, version, vocabulario, contexto=''):
        texto = texto_simple(consulta)
        if re.search(r'\bbiomas?\b', texto) and re.search(r'\b(?:cuantos?|cantidad|numero|total)\b', texto):
            # El resultado siempre especifica su versión: nunca se presenta como universal.
            elegida = version if version in {'1.21.1', '1.21.11', '26.1'} else '26.1'
            return 'biomas-cantidad-' + elegida
        if contexto and re.match(r'^[¿? ]*(?:y|ahora|mejor)\s+(?:(?:el|la|un|una|los|las)\s+)?[\w ]+[? ]*$', texto) and not re.search(r'\b(?:que|como|donde|para|por)\b', texto):
            texto = texto_simple(contexto)
        tipo = None
        if re.search(r'\b(?:durabilidad|apila\w*|stack|pila|cuantos usos|cuanto dura)\b', texto):
            tipo = 'items'
        elif re.search(r'\b(?:saturacion|hambre|alimenta\w*|puntos de comida)\b', texto):
            tipo = 'foods'
        elif re.search(r'\b(?:nivel maximo|maximo nivel|hasta que nivel|incompatib\w*)\b', texto):
            tipo = 'enchantments'
        elif re.search(r'\b(?:dureza|resistencia a explosiones|nivel de luz|cuanta luz|alumbra\w*|que suelta)\b', texto):
            tipo = 'blocks'
        elif re.search(r'\b(?:temperatura|precipitacion)\b', texto):
            tipo = 'biomes'
        elif re.search(r'\b(?:altura|anchura|ancho|tamano)\b', texto):
            tipo = 'entities'
        if tipo:
            entidades = vocabulario.reconocer(consulta)
            # "Luz" también nombra un bloque técnico; en una pregunta de iluminación
            # es la propiedad y no desplaza al objeto explícito (antorcha, farol...).
            if tipo == 'blocks' and not re.search(r'\bbloque de luz\b', texto_simple(consulta)):
                entidades = entidades - {'light'}
            candidatos = ['ficha-' + tipo + '-' + i for i in entidades]
            candidatos = [c for c in candidatos if c in self.ids]
            candidatos = [c for c in candidatos if not (c.startswith('ficha-blocks-wall_') and c.replace('ficha-blocks-wall_', 'ficha-blocks-', 1) in candidatos)]
            if len(candidatos) == 1:
                return candidatos[0]
        # Definiciones claras reciben la introducción del artículo, no una receta vecina.
        texto = re.sub(r'\s+en minecraft\b', '', texto_simple(consulta))
        definicion = re.fullmatch(r'\s*[¿?¡!]*\s*(?:que es|que son|explicame|para que sirve)\s+(?:(?:el|la|los|las|un|una)\s+)?(.+?)[?.!]*\s*', texto)
        if definicion:
            termino = definicion[1].strip(' ?!.')
            exacta = self.introducciones.get(termino)
            if exacta:
                return exacta
            patron = r'\b(?:un|una|el|la)\s+' + re.escape(termino) + r'(?:\s*\([^)]*\))?\s+(?:es|tiene|sirve|permite)\b'
            for registro, _ in self.fragmentos:
                if registro['consulta'].endswith('— Introducción') and re.search(patron, texto_simple(registro['respuesta'])):
                    return registro['id']
        return None
