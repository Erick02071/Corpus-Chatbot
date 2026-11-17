"""Registra la revisión de las 217 consultas cuyo título era insuficiente."""
import csv
import json
from pathlib import Path

import revisar_corpus as inicial

BASE = Path(__file__).resolve().parent
APROBAR = {
    'fabricar_construir': '11 18 32 86 167 202 282 309 375 565 640 761',
    'explorar_mundo': '15 16 516 603',
    'sobrevivir_combates': '66 193 211 249 253 459 540 646 702 732 800',
    'encantar_equipo': '84 393 552 787',
    'hacer_portal_nether': '138 152 582 680 785',
    'sobrevivir_nether': '315',
    'buscar_diamantes': '206',
    'gestionar_granjas': '181 216 244 391 527 637 655 673 768',
    'comerciar_aldeanos': '465 557',
}
EXCLUIR = {
    'Circuitos, granjas especializadas, estadísticas o automatizaciones que exceden el nivel inicial.':
        '2 4 5 7 12 45 52 54 59 67 70 74 76 81 88 116 131 139 154 155 157 159 162 173 186 197 198 199 245 259 264 265 273 297 311 312 314 334 341 374 385 399 402 412 437 444 445 461 462 481 486 495 497 505 518 524 543 546 547 558 561 563 571 576 586 587 592 599 663 664 670 687 716 726 736 749 750 773 802',
    'El cuerpo confirma comandos, personalización, creativo, mods, servidores específicos u otras ediciones.':
        '27 44 49 51 61 71 93 97 108 124 150 161 169 182 183 194 200 207 219 224 252 329 421 431 448 451 454 490 498 521 533 536 554 572 577 581 583 620 635 678 684 685 718 729 735 760 818',
    'Diagnóstico técnico, controles, fallos gráficos, archivos o configuración fuera del alcance inicial.':
        '1 8 80 98 111 113 251 263 347 367 392 394 416 442 472 474 496 564 615 720 724 746 751 755 767 783 794 807 808 816',
    'Curiosidades, desafíos, peticiones ambiguas o múltiples objetivos sin una intención única dentro del alcance inicial.':
        '82 106 164 279 295 303 306 369 386 473 531 782',
}


def main():
    contexto = json.loads((BASE / 'contexto_pendientes.json').read_text(encoding='utf-8'))
    with (BASE / 'corpus_revisado.csv').open(encoding='utf-8-sig') as f:
        filas = list(csv.DictReader(f))
    decisiones = {}
    for intencion, indices in APROBAR.items():
        for indice in map(int, indices.split()):
            decisiones[indice] = ('aprobado', intencion, 'El cuerpo confirma una consulta de supervivencia dentro del alcance. Respuesta y versión pendientes de verificar.')
    for motivo, indices in EXCLUIR.items():
        for indice in map(int, indices.split()):
            if indice in decisiones:
                raise ValueError(f'Decisión repetida: {indice}')
            decisiones[indice] = ('descartado', '', motivo)
    resueltos_titulo = {
        int(i) for grupo in (inicial.APROBACIONES, inicial.DESCARTES)
        for indices in grupo.values() for i in indices.split()
    }
    pendientes = set(range(len(filas))) - resueltos_titulo
    if set(decisiones) != pendientes:
        raise ValueError(f'Faltan: {sorted(pendientes-set(decisiones))}; sobran: {sorted(set(decisiones)-pendientes)}')
    salida = {}
    for i, (estado, intencion, motivo) in decisiones.items():
        fila = filas[i]
        pregunta = contexto[fila['id_pregunta']]
        if str(pregunta['question_id']) != fila['id_pregunta']:
            raise ValueError('El contexto no corresponde a la pregunta')
        salida[fila['id_pregunta']] = {
            'utterance': fila['utterance'], 'estado_revision': estado,
            'intencion_revisada': intencion, 'observaciones': motivo,
            'metodo_revision': 'revision_titulo_y_cuerpo',
        }
    (BASE / 'decisiones_contexto.json').write_text(json.dumps(salida, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'Decisiones contextualizadas: {len(salida)}')


if __name__ == '__main__':
    main()
