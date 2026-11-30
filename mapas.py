"""Reconoce enlaces públicos de Seed Map sin descargar ni reproducir su mapa."""
import re
from urllib.parse import parse_qs, urlsplit


def enlace_chunkbase(texto):
    encontrado = re.search(r'https://(?:www\.)?chunkbase\.com/apps/seed-map(?:[#?][^\s<>]*)?', texto, re.I)
    if not encontrado:
        return None
    enlace = encontrado.group().rstrip(').,]')
    partes = urlsplit(enlace)
    if partes.hostname not in {'chunkbase.com', 'www.chunkbase.com'} or partes.path != '/apps/seed-map':
        return None
    parametros = parse_qs(partes.fragment)
    semilla = parametros.get('seed', [''])[0]
    if not re.fullmatch(r'-?\d{1,19}', semilla) or not -(2**63) <= int(semilla) < 2**63:
        return None
    plataforma = parametros.get('platform', [''])[0]
    dimension = parametros.get('dimension', [''])[0]
    return {'enlace': enlace, 'semilla': semilla, 'plataforma': plataforma, 'dimension': dimension}
