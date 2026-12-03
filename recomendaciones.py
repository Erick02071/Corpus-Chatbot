"""Reconoce solicitudes de consejo dentro de los temas documentados."""
import re

from reglas_chat import texto_simple


def recomendacion(texto):
    texto = texto_simple(texto)
    if re.search(r'\b(?:crafte\w*|fabric\w*|receta\w*|bugs?|fallos?|duplic\w*)\b', texto):
        return None
    pide = re.search(r'\b(?:recom\w*|aconsej\w*|consejos?|suger\w*|mejor\w*|conviene|que (?:material(?:es)?|bloques?|llevo|llevar|necesito|uso)|por donde empiezo|como (?:empiezo|empezar|sobrevivir))\b', texto)
    if not pide:
        return None
    if re.search(r'\b(?:constru\w*|casas?|casitas?|refugios?|pared\w*|techos?|decor\w*)\b', texto):
        estilo = re.search(r'\b(?:bonit\w*|estilos?|rustic\w*|modern\w*|medieval\w*|decor\w*|paleta\w*)\b', texto)
        return 'recomendacion-estilo' if estilo else 'recomendacion-construccion'
    if re.search(r'\b(?:explor\w*|expedicion\w*|excursion\w*|viaj\w*|aventur\w*)\b', texto):
        # No sustituir peticiones especializadas por un equipo genérico del Overworld.
        if re.search(r'\b(?:nether|end|cuevas?|warden|ocean\w*)\b', texto):
            return None
        return 'recomendacion-exploracion'
    if re.search(r'\b(?:supervivencia|sobreviv\w*|primera noche|primer dia|principiante\w*)\b', texto):
        return 'recomendacion-supervivencia'
    return None
