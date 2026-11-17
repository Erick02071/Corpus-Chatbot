"""Integra traducciones revisadas y palabras clave en español al corpus aprobado."""
import csv
import hashlib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
OBSERVACIONES = {
    7: 'Título de origen poco claro. Traducción apoyada en el cuerpo ya descargado, que pregunta por señales cercanas a una fortaleza.',
    30: 'Título demasiado general. El cuerpo describe un zombi cuyo casco desapareció; conviene formular una consulta específica al preparar respuestas.',
    39: 'La habilitación de sacos depende de la versión. Verificar la versión de la publicación antes de redactar la respuesta.',
    49: 'Título fragmentario. Consultar el cuerpo para precisar si pregunta por esquilado manual o automatización.',
    75: 'La frase original describe una observación; consultar el cuerpo antes de convertirla en una pregunta.',
    83: 'La publicación menciona reproducción y cultivo. Determinar la petición principal con su cuerpo antes de entrenar.',
    104: 'Gólem sin especificar en el título. El cuerpo ya descargado habla de construir uno con bloques de hierro.',
    108: 'Título demasiado general. El cuerpo descargado pregunta cómo dormir en una casa con monstruos en una cueva cercana.',
    110: 'Distinguir retirar, mover y romper un soporte. Consultar el cuerpo antes de responder.',
    114: 'El título no identifica los biomas ni la combinación. Se necesita el cuerpo para especificar la consulta.',
    130: 'Verificar edición en el cuerpo por la mención de mapa localizador.',
    154: 'Título fragmentario; precisar el problema del mapa de pared en el cuerpo.',
    173: 'Consulta sobre un diseño específico. Verificar si debe excluirse por automatización avanzada.',
    178: 'El título no describe el problema concreto del criadero. Consultar el cuerpo.',
    192: 'La versión 1.14.30 indicada en el título es inconsistente con la edición Java declarada. Verificar edición en la fuente.',
    214: 'Título general. El cuerpo descargado pregunta si una granja en superficie sigue funcionando al estar en un generador subterráneo.',
    222: 'El título solo nombra el tema; se necesita el cuerpo para conocer la petición.',
    235: 'La expresión original seed packs es ambigua; comprobar el objeto y la cantidad en el cuerpo.',
    239: 'Título general; precisar en el cuerpo la duda sobre encantamientos múltiples.',
    257: 'Título fragmentario. Precisar en el cuerpo qué ayuda necesita con el cultivo de patatas.',
    274: 'El mensaje de muerte aparece en una imagen de la publicación. Transcribirlo antes de usar la frase para responder.',
    288: 'Título fragmentario. Verificar en el cuerpo qué se quiere saber sobre romper la mesa.',
    291: 'Consulta específica de una snapshot antigua. Verificar si se trata de un fallo técnico fuera del alcance.',
    327: 'Título general. Precisar en el cuerpo si pregunta por pistones u otro mecanismo.',
    338: 'El cuerpo descargado aclara que el problema es el enlace de portales del techo del Nether. Preparar una formulación específica.',
    342: 'Título general. Se necesita el cuerpo para describir qué enlaces no coinciden.',
}


def normalizar(texto):
    texto = unicodedata.normalize('NFKD', texto.casefold())
    return ' '.join(re.sub(r'[^\w]+', ' ', ''.join(c for c in texto if not unicodedata.combining(c))).split())


def main():
    ruta = BASE / 'corpus_aprobado.csv'
    firma = hashlib.sha256(ruta.read_bytes()).hexdigest()
    manifiesto = BASE / 'traducciones_fuente.json'
    if manifiesto.exists():
        anterior = json.loads(manifiesto.read_text(encoding='utf-8'))
        if anterior['sha256_corpus_aprobado'] != firma:
            raise ValueError('El corpus aprobado cambió. Revisar la correspondencia de las traducciones.')
    with ruta.open(encoding='utf-8-sig', newline='') as archivo:
        lector = csv.DictReader(archivo)
        campos = list(lector.fieldnames)
        filas = list(lector)
    traducciones = {}
    for linea in (BASE / 'traducciones_revisadas.txt').read_text(encoding='utf-8').splitlines():
        indice, frase, claves = linea.split('|')
        indice = int(indice)
        if indice in traducciones or not frase.strip() or not claves.strip():
            raise ValueError(f'Traducción vacía o repetida: {indice}')
        traducciones[indice] = (frase, claves)
    if set(traducciones) != set(range(len(filas))):
        raise ValueError('Debe existir exactamente una traducción por pregunta aprobada.')

    campos += ['id_frase', 'utterance_es', 'palabras_clave_es', 'idioma_es',
               'origen_frase', 'id_frase_base', 'estado_revision_es',
               'observaciones_es', 'version_minecraft', 'duplicado_es_de', 'id_respuesta']
    vistos = {}
    decisiones = []
    for indice, fila in enumerate(filas):
        frase, claves = traducciones[indice]
        identificador = 'arqade-' + fila['id_pregunta'] + '-es'
        llave = normalizar(frase)
        duplicado = vistos.get(llave, '')
        vistos.setdefault(llave, identificador)
        observacion = OBSERVACIONES.get(indice, '')
        estado = 'requiere_contexto' if observacion else 'traduccion_revisada'
        if duplicado:
            observacion += ' Traducción equivalente a otro registro; mantener en el mismo grupo al evaluar o deduplicar antes de entrenar.'
        versiones = re.findall(r'\b(?:1\.\d+(?:\.\d+)?|\d{2}w\d{2}[a-z])\b', fila['utterance'])
        fila.update({
            'id_frase': identificador, 'utterance_es': frase,
            'palabras_clave_es': ' | '.join(c.strip() for c in claves.split(',')),
            'idioma_es': 'es', 'origen_frase': 'traduccion',
            'id_frase_base': 'arqade-' + fila['id_pregunta'],
            'estado_revision_es': estado, 'observaciones_es': observacion.strip(),
            'version_minecraft': ' | '.join(dict.fromkeys(versiones)),
            'duplicado_es_de': duplicado, 'id_respuesta': '',
        })
        decisiones.append({
            'id_pregunta': fila['id_pregunta'], 'utterance': fila['utterance'],
            'utterance_es': frase, 'palabras_clave_es': fila['palabras_clave_es'],
        })
    with (BASE / 'corpus_espanol.csv').open('w', encoding='utf-8-sig', newline='') as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(filas)
    manifiesto.write_text(json.dumps({
        'sha256_corpus_aprobado': firma, 'traducciones': decisiones,
    }, ensure_ascii=False, indent=2), encoding='utf-8')
    resumen = {
        'preguntas_traducidas': len(filas),
        'estados': dict(Counter(f['estado_revision_es'] for f in filas)),
        'duplicados_es_exactos_normalizados': sum(bool(f['duplicado_es_de']) for f in filas),
        'version_expresa_en_titulo': sum(bool(f['version_minecraft']) for f in filas),
        'respuestas_preparadas': 0,
    }
    (BASE / 'resumen_espanol.json').write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(resumen, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
