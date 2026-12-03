"""Selección de síntesis documentadas por objeto y operación solicitada."""
import re

from reglas_chat import texto_simple


def guia_aplicable(consulta):
    t = texto_simple(consulta)
    if re.search(r'\bnether\b', t) and re.search(r'\bend\b', t) and re.search(r'\b(?:difer\w*|compar\w*|iguales?)\b', t):
        return 'guia-dimensiones'
    if 'brujula' in t and re.search(r'\b(?:apunta|lleva|cama|aparicion|spawn|orient\w*)\b', t):
        return 'guia-brujula'
    if re.search(r'\bdiamantes?\b', t) and re.search(r'\b(?:altura|capas?|niveles?|profundidad)\b', t):
        return 'guia-altura-diamantes'
    if 'tolva' in t and 'redstone' in t and re.search(r'\b(?:bloqu\w*|mover|recibir|recibe|transfer\w*|activa\w*|desactiva\w*)\b', t):
        return 'guia-tolva-redstone'
    if re.search(r'\b(?:escombros?|ancient debris)\b', t) and re.search(r'\b(?:fragment\w*|fund\w*|consig\w*|obten\w*)\b', t):
        return 'mundo-escombros'
    return None
