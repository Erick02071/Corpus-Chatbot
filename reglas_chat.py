"""Predicados y reglas de conversación sin acceso a red ni al estado de la interfaz."""
import re
import unicodedata
from urllib.parse import urlencode

PATRON_VERSION = r'(?:1\.\d+(?:\.\d+)?|(?:2[6-9]|[3-9]\d)\.\d+(?:\.\d+)?|\d{2}w\d{2}[a-z])'


def texto_simple(texto):
    texto = unicodedata.normalize('NFKD', texto.casefold())
    return ''.join(c for c in texto if not unicodedata.combining(c))


def es_afirmacion_util(texto):
    return texto_simple(texto).strip(' .!¡') in {
        'gracias', 'muchas gracias', 'si gracias', 'eso era', 'me sirvio', 'sirvio', 'correcto', 'perfecto', 'si me ayudo'
    }


def extraer_ensenanza(texto):
    encontrado = re.match(r'^(?:aprende(?: que)?|recuerda que|guarda que)\s*[:,-]?\s+(.+)', texto, re.I)
    return encontrado.group(1).strip() if encontrado else ''


def es_seguimiento(texto):
    return bool(re.match(r'^(?:y\b|pero\b|entonces\b|eso\b|esa\b|ese\b|tambien\b|ahora\b|mejor\b|con que\b|a que altura\b|en que capa\b)',
                         texto_simple(texto).lstrip(' ¿¡')))


def regla_ajena(texto):
    simple = texto_simple(texto)
    if re.search(r'\b(?:bedrock|mods?|modpack|forge|fabric)\b', simple) and not re.search(r'\bsin (?:mods?|modificaciones)\b', simple):
        return 'edicion'
    if re.search(r'\bportal\b.*\bcielo\b', simple):
        return 'edicion'
    if re.search(r'\b(?:pizza|cocinar|receta de cocina|pastel de chocolate|gastronomia)\b', simple):
        return 'cocina'
    if re.search(r'\b(?:francia|capital de|dolar|euros|anillo|joyeria|futbol|politica|presidente|laptop|comprar una computadora|galaxias?|astronomia|planetas?|peliculas?|cine)\b', simple):
        return 'general'
    if re.search(r'\b(?:python|javascript|programar|programacion|html)\b', simple):
        return 'programacion'
    return ''


def respuesta_ajena(texto, categoria='general'):
    reglas = (
        (lambda c: c == 'cocina', 'Mi horno solo sabe cocinar dentro de Minecraft. Para recetas del mundo real, puedes buscar aquí.'),
        (lambda c: c == 'programacion', 'Mi pico todavía no compila programas. Yo te ayudo con Minecraft; para ese tema puedes buscar aquí.'),
        (lambda c: c == 'edicion', 'Ese bloque queda fuera de mi inventario actual: mi base cubre Minecraft Java sin mods. Puedes buscar información específica aquí.'),
        (lambda c: True, 'Creo que ese tema está en otra dimensión. Yo me quedo en Minecraft; puedes seguir esa búsqueda aquí.'),
    )
    texto_respuesta = next(respuesta for predicado, respuesta in reglas if predicado(categoria))
    return texto_respuesta, 'https://duckduckgo.com/?' + urlencode({'q': texto})


def es_version(texto):
    return bool(re.fullmatch(PATRON_VERSION, texto.strip().lower()))


def separar_preguntas(texto):
    if texto.count('?') < 2:
        return (texto,)
    partes = re.findall(r'[^?]+\??', texto)
    return tuple(filter(None, map(lambda p: re.sub(r'^\s*y\s+', '', p.strip(), flags=re.I), partes)))
