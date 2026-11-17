"""Descarga preguntas aprobadas y respuestas aceptadas como fuentes de trabajo."""
import csv
import json
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

BASE = Path(__file__).resolve().parent


def descargar(tipo, ids, destino):
    datos_guardados = json.loads(destino.read_text(encoding='utf-8')) if destino.exists() else {}
    faltantes = [str(i) for i in ids if str(i) not in datos_guardados]
    for inicio in range(0, len(faltantes), 100):
        lote = faltantes[inicio:inicio + 100]
        consulta = urlencode({'site': 'gaming', 'filter': 'withbody', 'pagesize': 100})
        url = f'https://api.stackexchange.com/2.3/{tipo}/' + ';'.join(lote) + '?' + consulta
        with urlopen(url, timeout=40) as respuesta:
            datos = json.load(respuesta)
        campo = 'question_id' if tipo == 'questions' else 'answer_id'
        for item in datos['items']:
            datos_guardados[str(item[campo])] = item
        destino.write_text(json.dumps(datos_guardados, ensure_ascii=False, indent=2), encoding='utf-8')
        print(f'{tipo}: {len(datos_guardados)} registros', flush=True)
        time.sleep(max(0.5, datos.get('backoff', 0)))
    return datos_guardados


def main():
    with (BASE / 'corpus_aprobado.csv').open(encoding='utf-8-sig') as f:
        ids = [r['id_pregunta'] for r in csv.DictReader(f)]
    preguntas = descargar('questions', ids, BASE / 'fuentes_preguntas.json')
    aceptadas = [q['accepted_answer_id'] for q in preguntas.values() if 'accepted_answer_id' in q]
    respuestas = descargar('answers', aceptadas, BASE / 'fuentes_respuestas.json')
    print(f'Preguntas: {len(preguntas)}; respuestas aceptadas: {len(respuestas)}')
    destino = BASE / 'fuentes_todas_respuestas.json'
    todas = json.loads(destino.read_text(encoding='utf-8')) if destino.exists() else {}
    for inicio in range(0, len(ids), 50):
        lote = ids[inicio:inicio + 50]
        pagina = 1
        while True:
            consulta = urlencode({'site': 'gaming', 'filter': 'withbody', 'pagesize': 100,
                                  'sort': 'votes', 'order': 'desc', 'page': pagina})
            url = 'https://api.stackexchange.com/2.3/questions/' + ';'.join(lote) + '/answers?' + consulta
            with urlopen(url, timeout=40) as respuesta:
                datos = json.load(respuesta)
            for item in datos['items']:
                todas[str(item['answer_id'])] = item
            destino.write_text(json.dumps(todas, ensure_ascii=False, indent=2), encoding='utf-8')
            time.sleep(max(0.5, datos.get('backoff', 0)))
            if not datos.get('has_more'):
                break
            pagina += 1
        print(f'Respuestas de la comunidad guardadas: {len(todas)}', flush=True)


if __name__ == '__main__':
    main()
