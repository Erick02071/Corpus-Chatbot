"""Guarda el contexto de preguntas pendientes utilizando la API pública."""
import csv
import json
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

BASE = Path(__file__).resolve().parent


def main():
    with (BASE / 'corpus_revisado.csv').open(encoding='utf-8-sig') as archivo:
        pendientes = [r['id_pregunta'] for r in csv.DictReader(archivo) if r['estado_revision'] == 'pendiente']
    destino = BASE / 'contexto_pendientes.json'
    contexto = json.loads(destino.read_text(encoding='utf-8')) if destino.exists() else {}
    faltantes = [i for i in pendientes if i not in contexto]
    for inicio in range(0, len(faltantes), 100):
        lote = faltantes[inicio:inicio + 100]
        consulta = urlencode({'site': 'gaming', 'filter': 'withbody', 'pagesize': 100})
        url = 'https://api.stackexchange.com/2.3/questions/' + ';'.join(lote) + '?' + consulta
        with urlopen(url, timeout=40) as respuesta:
            datos = json.load(respuesta)
        for item in datos['items']:
            contexto[str(item['question_id'])] = item
        destino.write_text(json.dumps(contexto, ensure_ascii=False, indent=2), encoding='utf-8')
        print(f'Contextos guardados: {len(contexto)} / {len(pendientes)}', flush=True)
        time.sleep(max(0.5, datos.get('backoff', 0)))
    ausentes = [i for i in pendientes if i not in contexto]
    print(f'No disponibles: {ausentes}')


if __name__ == '__main__':
    main()
