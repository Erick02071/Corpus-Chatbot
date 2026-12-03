"""Genera un informe local con resultados, límites y conversaciones inspeccionables."""
import html
import json
from pathlib import Path

BASE = Path(__file__).parent / 'evaluaciones'


def e(texto):
    return html.escape(str(texto))


def main():
    contenido = ['''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Evaluación funcional del chatbot · 3 diciembre 2026</title>
<style>body{font:16px/1.6 system-ui,sans-serif;max-width:1000px;margin:40px auto;padding:0 22px;color:#24302b;background:#fafbf8}h1{line-height:1.2}h2{margin-top:2em}details{background:white;border:1px solid #d6ddd4;border-radius:8px;padding:12px 16px;margin:10px 0}summary{cursor:pointer}pre{white-space:pre-wrap;font:inherit;background:#f1f4ef;padding:14px;border-radius:6px}.ok{color:#245e32}.fallo{color:#944015}small{color:#56645c}li{margin:6px 0}a{overflow-wrap:anywhere}table{border-collapse:collapse;width:100%}td,th{padding:9px;border-bottom:1px solid #d6ddd4;text-align:left}</style>
<h1>Evaluación funcional del chatbot</h1><p>Fecha: 3 de diciembre de 2026. Preguntas sintéticas; conversaciones y SQLite de prueba, sin datos del usuario.</p>
<p>La revisión se centra en funcionamiento. La presentación académica de la estructura del corpus queda pendiente.</p>
<h2>Método y límites</h2><p>50 preguntas nuevas y seis diálogos (20 turnos). Se comprueban datos esperados, estados, procedencia e imágenes de ciertos cambios de material. La primera ejecución fue una línea base; al usar sus fallos para modificar el código, los casos pasaron a ser regresión. No miden la exactitud general de Minecraft.</p>
<p>La reserva adicional tuvo doce preguntas inicialmente no utilizadas para ajustar. Sus fallos también se corrigieron después: su repetición final ya no es una prueba independiente. No se presenta un porcentaje de conocimiento universal.</p>
<h2>Revisión manual del evaluador</h2><ul><li>Línea base: 38/70 coincidencias automáticas. Tres fallos eran equivalencias válidas: vara de breeze/brisa, nivel V/5 y ciegas/ciego. Revisión semántica: 41/70, sin ocultar el resultado original.</li><li>Reserva inicial: el contador decía 10/12, pero había un falso positivo: buscaba 6 dentro de 0.6 y aceptaba la patata cruda en lugar de asada. Revisión manual: 9/12.</li><li>Se corrigió el evaluador para comparar valores numéricos completos, admitir representaciones equivalentes y separar versiones como 1.6.1 de un dato 6.</li></ul>
<h2>Causas corregidas</h2><ul><li>Signos iniciales de interrogación y seguimientos como «ahora», «mejor» o «y una de…».</li><li>Declaraciones de versión, sustitución de materiales, plurales y variantes regionales de nombres.</li><li>Confusión entre la mesa donde se fabrica y el objeto solicitado; definiciones que devolvían recetas.</li><li>Propiedades confundidas con objetos: «luz» se interpretaba como el bloque técnico Light.</li><li>Recuperación de coordenadas personales y cambio de alimento manteniendo la propiedad consultada.</li><li>Respuestas de otros temas por falta de cobertura; límites explícitos para ediciones, recetas o minerales sin documentación.</li><li>Referencias específicas de preguntas de seguimiento y cuatro síntesis documentadas: dimensiones, brújula, minería y tolvas.</li></ul>
<h2>Interpretación</h2><p>«Cumple» significa que supera los criterios definidos para ese caso. Incluye aclaraciones y abstenciones previstas, no solo respuestas factuales. Los patrones no sustituyen una revisión humana completa. El modelo local puede equivocarse aunque cite documentos; la velocidad de Ollama continúa dependiendo del equipo y la carga.</p>''']
    comprobaciones = BASE/'verificaciones_2026-12-03.json'
    if comprobaciones.exists():
        contenido.append('<h2>Validaciones ejecutadas</h2><pre>'+e(comprobaciones.read_text(encoding='utf-8'))+'</pre>')
    for nombre in ['linea_base_2026-12-03','final_2026-12-03','reserva_2026-12-03','reserva_corregida_2026-12-03']:
        datos = json.loads((BASE/(nombre+'.json')).read_text(encoding='utf-8'))
        contenido.append(f'<h2>{e(nombre)}</h2><p>{datos["cumplen"]}/{datos["turnos_evaluados"]} coincidencias automáticas. Modo: {e(datos["modo"])}.</p>')
        for r in datos['resultados']:
            clase = 'ok' if r['cumple'] else 'fallo'
            contenido.append(f'<details><summary class="{clase}">{e(r["grupo"])} · turno {r["turno"]} · {"Cumple" if r["cumple"] else "Revisar"} · {e(r["pregunta"])}</summary><pre>{e(r["respuesta"])}</pre><p>Estado: {e(r["estado"])}. Tiempo del motor: {r["segundos"]} s. Identificador: {e(r["id"])}.</p><p>Criterios de contenido: {e(r["contiene"])}. Estados admitidos: {e(r["estados"])}. Fallos: {e(r["fallos"])}.</p>')
            for u in r['fuentes']:
                if u:
                    contenido.append(f'<p><a href="{e(u)}">{e(u)}</a></p>')
            contenido.append('</details>')
    for nombre in ['ollama_real_2026-12-03','ollama_seguimiento_corregido_2026-12-03','seguimiento_hibrido_final_2026-12-03']:
        ruta = BASE/(nombre+'.json')
        if ruta.exists():
            d = json.loads(ruta.read_text(encoding='utf-8'))
            contenido.append(f'<h2>{e(nombre)}</h2><p>Modelo: {e(d["modelo"])}. La prueba original coincidió con comprobaciones automatizadas en el equipo; los tiempos no son un benchmark aislado. Las repeticiones restauran el primer turno real. La primera corrección de referencias todavía falló. La solución final usa el corpus directamente para continuaciones breves respaldadas; no se presenta como una generación exitosa de Ollama.</p>')
            for r in d.get('resultados',[d]):
                contenido.append(f'<details open><summary>{e(r["pregunta"])} · {r["segundos"]} s</summary><pre>{e(r["texto"])}</pre><p>Estado: {e(r["estado"])}. Llamadas a Ollama registradas: {e(r.get('llamadas_ollama', 'ver prueba original'))}. Fuentes: {e(r["fuentes"])}.</p></details>')
    contenido.append('<h2>Repetir</h2><pre>python evaluar_conversaciones.py\npython evaluar_reserva.py\npython -m unittest discover -q</pre><p>Los JSON junto a este informe conservan los resultados completos. La prueba de Ollama requiere su servicio y el modelo descargado; las demás pruebas usan el corpus local.</p></html>')
    ruta = BASE/'informe_2026-12-03.html'
    ruta.write_text('\n'.join(contenido),encoding='utf-8')
    print(ruta)


if __name__ == '__main__':
    main()
