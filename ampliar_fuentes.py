"""Recopila preguntas y respuestas aceptadas; todavía requieren revisión en español."""
import argparse
import gzip
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE = Path(__file__).resolve().parent


def pedir(ruta, **parametros):
    consulta = urlencode({'site': 'gaming', 'filter': 'withbody', 'pagesize': 100, **parametros})
    peticion = Request('https://api.stackexchange.com/2.3/' + ruta + '?' + consulta,
                       headers={'User-Agent': 'CorpusMinecraftEducativo/2.0', 'Accept-Encoding': 'gzip'})
    with urlopen(peticion, timeout=35) as respuesta:
        contenido = respuesta.read()
        if respuesta.headers.get('Content-Encoding') == 'gzip':
            contenido = gzip.decompress(contenido)
    datos = json.loads(contenido)
    if 'error_id' in datos:
        raise RuntimeError(datos.get('error_message', 'Error de la API'))
    time.sleep(max(0.5, datos.get('backoff', 0)))
    return datos


def recopilar():
    destino = BASE / 'fuentes_complementarias'
    destino.mkdir(exist_ok=True)
    preguntas = {}
    for orden in ('votes', 'activity', 'creation'):
        datos = pedir('search/advanced', tagged='minecraft-java-edition', accepted='True',
                      sort=orden, order='desc')
        for pregunta in datos['items']:
            preguntas[pregunta['question_id']] = pregunta
        if datos.get('quota_remaining', 1) == 0:
            break
    ids = list({str(p['accepted_answer_id']) for p in preguntas.values()})
    respuestas = {}
    for inicio in range(0, len(ids), 100):
        datos = pedir('answers/' + ';'.join(ids[inicio:inicio + 100]))
        respuestas.update({a['answer_id']: a for a in datos['items']})
        if datos.get('quota_remaining', 1) == 0:
            break
    filas = [{'pregunta': p, 'respuesta': respuestas[p['accepted_answer_id']],
              'estado': 'pendiente_revision_espanol'} for p in preguntas.values()
             if p['accepted_answer_id'] in respuestas]
    resultado = {'fuente': 'Arqade / Stack Exchange API',
                 'recopilado_utc': datetime.now(timezone.utc).isoformat(),
                 'criterio': 'Java, respuesta aceptada; mezcla de votos, actividad y creación',
                 'nota': 'Aceptada no equivale a vigente. Revisar edición, versión y exactitud antes de integrar.',
                 'registros': filas}
    (destino / 'arqade_aceptadas.json').write_text(json.dumps(resultado, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'{len(filas)} preguntas con respuesta completa y atribución guardadas.')


if __name__ == '__main__':
    argparse.ArgumentParser(description=__doc__).parse_args()
    recopilar()
