"""Integra decisiones de contexto y construye la base de respuestas con fuentes."""
import csv
import json
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent


def guardar_csv(nombre, campos, filas):
    with (BASE / nombre).open('w', encoding='utf-8-sig', newline='') as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(filas)


def main():
    with (BASE / 'corpus_espanol.csv').open(encoding='utf-8-sig', newline='') as archivo:
        lector = csv.DictReader(archivo)
        campos = list(lector.fieldnames)
        filas = list(lector)
    decisiones = json.loads((BASE / 'resoluciones_observaciones.json').read_text(encoding='utf-8'))
    preguntas = json.loads((BASE / 'fuentes_preguntas.json').read_text(encoding='utf-8'))
    fuentes = json.loads((BASE / 'fuentes_todas_respuestas.json').read_text(encoding='utf-8'))
    redactadas = {}
    ruta_redactadas = BASE / 'respuestas_redactadas.txt'
    if ruta_redactadas.exists():
        for linea in ruta_redactadas.read_text(encoding='utf-8').splitlines():
            id_pregunta, tipo, texto = linea.split('|', 2)
            if id_pregunta in redactadas or tipo not in ('informativa', 'aclaracion') or not texto.strip():
                raise ValueError('Respuesta repetida, vacía o con tipo inválido')
            redactadas[id_pregunta] = (tipo, texto)
    usadas = set()
    por_pregunta = {}
    for respuesta in fuentes.values():
        por_pregunta.setdefault(str(respuesta['question_id']), []).append(respuesta)
    for respuestas in por_pregunta.values():
        respuestas.sort(key=lambda a: (a.get('is_accepted', False), a['score']), reverse=True)

    preparadas, excluidas, respuestas = [], [], []
    for indice, fila in enumerate(filas):
        decision = decisiones.get(str(indice))
        if decision:
            if fila['estado_revision_es'] != 'requiere_contexto':
                raise ValueError('Las decisiones deben corresponder a las 26 observaciones iniciales.')
            fila['observaciones_es'] = decision['motivo']
            if decision['estado'] == 'descartar':
                fila['estado_revision_es'] = 'descartado_tras_contexto'
                excluidas.append(fila)
                continue
            # Se conserva la traducción literal y se agrega la consulta precisada.
            fila['estado_revision_es'] = 'contexto_resuelto'
            fila['version_minecraft'] = decision['version']
        fila['consulta_es'] = decision['consulta'] if decision else fila['utterance_es']
        id_respuesta = 'respuesta-' + fila['id_pregunta']
        fila['id_respuesta'] = id_respuesta
        preparadas.append(fila)
        pregunta = preguntas[fila['id_pregunta']]
        candidatas = por_pregunta.get(fila['id_pregunta'], [])
        fuente = candidatas[0] if candidatas else {}
        id_fuente = fuente.get('answer_id', '')
        autor = fuente.get('owner', {})
        fuente_extra = decision.get('fuente_adicional', '') if decision else ''
        texto = decision.get('respuesta', '') if decision else ''
        estado = decision['estado_respuesta'] if decision else (
            'pendiente_redaccion_y_verificacion' if fuente else 'pendiente_fuente'
        )
        tipo = ('aclaracion' if estado.startswith('aclaracion') else 'informativa') if texto else ''
        observaciones = decision['motivo'] if decision else 'La fuente candidata debe leerse y contrastarse antes de redactar una respuesta. La aceptación o puntuación en el foro no demuestra vigencia.'
        if fila['id_pregunta'] in redactadas:
            if decision:
                raise ValueError('Una respuesta nueva intenta reemplazar una decisión contextual previa.')
            tipo, texto = redactadas[fila['id_pregunta']]
            usadas.add(fila['id_pregunta'])
            if tipo == 'informativa' and not fuente:
                raise ValueError('Una respuesta informativa necesita una fuente de respuesta.')
            estado = 'redactada_con_fuente' if tipo == 'informativa' else 'aclaracion_contextual'
            observaciones = (
                'Síntesis en español del caso descrito por la fuente; comprobar compatibilidad antes de aplicarla a otra versión.'
                if tipo == 'informativa' else
                'Solicita datos concretos o advierte una limitación de la evidencia. No presenta la fuente candidata como una solución confirmada.'
            )
        respuestas.append({
            'id_respuesta': id_respuesta, 'id_pregunta': fila['id_pregunta'],
            'intencion': fila['intencion'], 'consulta_cubierta': fila['consulta_es'],
            'respuesta_es': texto, 'estado_revision': estado,
            'tipo_respuesta': tipo,
            'version_minecraft': fila['version_minecraft'],
            'url_pregunta': fila['url'],
            'url_respuesta_fuente': f'https://gaming.stackexchange.com/a/{id_fuente}' if id_fuente else '',
            'id_respuesta_fuente': id_fuente,
            'fuente_oficial_adicional': fuente_extra,
            'autor_respuesta_fuente': autor.get('display_name', ''),
            'url_autor_respuesta_fuente': autor.get('link', ''),
            'licencia_respuesta_fuente': fuente.get('content_license', ''),
            'respuesta_aceptada': fuente.get('is_accepted', '') if fuente else '',
            'puntuacion_fuente': fuente.get('score', '') if fuente else '',
            'metodo_redaccion': 'sintesis_del_asistente_con_fuentes' if texto else '',
            'observaciones': observaciones,
            'verificacion_vigencia': 'contrastada_para_Java_1.21.2' if fuente_extra else 'pendiente_para_version_objetivo',
        })
    if usadas != set(redactadas):
        raise ValueError('Hay respuestas redactadas que no pertenecen al corpus preparado.')
    if len(decisiones) != 26 or len(preparadas) + len(excluidas) != 353:
        raise ValueError('No cuadran las decisiones y los registros de entrada.')
    guardar_csv('corpus_espanol_preparado.csv', campos + ['consulta_es'], preparadas)
    guardar_csv('exclusiones_contexto_espanol.csv', campos, excluidas)
    guardar_csv('respuestas.csv', list(respuestas[0]), respuestas)
    resumen = {
        'observaciones_resueltas': len(decisiones),
        'descartadas_tras_contexto': len(excluidas),
        'consultas_conservadas': len(preparadas),
        'respuestas_redactadas': sum(bool(r['respuesta_es']) for r in respuestas),
        'respuestas_informativas_redactadas': sum(r['tipo_respuesta'] == 'informativa' for r in respuestas),
        'aclaraciones_redactadas': sum(r['tipo_respuesta'] == 'aclaracion' for r in respuestas),
        'respuestas_vacias': sum(not r['respuesta_es'] for r in respuestas),
        'estados_respuestas': dict(Counter(r['estado_revision'] for r in respuestas)),
    }
    (BASE / 'resumen_respuestas.json').write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(resumen, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
