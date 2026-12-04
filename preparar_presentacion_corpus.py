"""Genera evidencias y una guía offline de la estructura real del corpus.

Solo lee el corpus. Las demostraciones utilizan SQLite en memoria; no abre la
base de conversaciones del usuario ni vuelve a recopilar páginas.
"""
import csv
import hashlib
import html
import json
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from chatbot import Chatbot

BASE = Path(__file__).resolve().parent
SALIDA = BASE / 'presentacion'


def leer_csv(nombre):
    with (BASE / nombre).open(encoding='utf-8-sig', newline='') as archivo:
        lector = csv.DictReader(archivo)
        return list(lector), list(lector.fieldnames)


def leer_json(nombre):
    return json.loads((BASE / nombre).read_text(encoding='utf-8'))


def guardar(nombre, datos):
    (SALIDA / nombre).write_text(json.dumps(datos,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def e(texto):
    return html.escape(str(texto))


def enlace(ruta, etiqueta=None):
    return f'<a href="../{e(ruta)}">{e(etiqueta or ruta)}</a>'


def principal():
    SALIDA.mkdir(exist_ok=True)
    nombres_csv = ['preguntas_arqade.csv','corpus_anotado.csv','corpus_revisado.csv','corpus_aprobado.csv','corpus_espanol.csv','corpus_espanol_preparado.csv','respuestas.csv']
    tablas = {}
    archivos = []
    for nombre in nombres_csv:
        filas, campos = leer_csv(nombre)
        tablas[nombre] = filas
        archivos.append({'archivo':nombre,'filas':len(filas),'campos':campos,'sha256':hashlib.sha256((BASE/nombre).read_bytes()).hexdigest()})
    bot = Chatbot(usuario='demostracion-corpus',ruta_memoria=':memory:')
    try:
        grupos = [
            ('Foro Arqade activo','respuestas.csv',sum(f['origen']=='corpus_arqade' for f in bot.filas),'Consultas y respuestas/admisiones de límite del corpus preparado; el borrador se excluye.'),
            ('Síntesis básicas','conocimientos_basicos.json',len(leer_json('conocimientos_basicos.json')),'Explicaciones documentadas de temas frecuentes.'),
            ('Síntesis complementarias','conocimientos_complementarios.json',len(leer_json('conocimientos_complementarios.json')),'Cinco síntesis de publicaciones adicionales, con atribución.'),
            ('Bugs, trucos y atajos','conocimientos_tecnicos.json',len(leer_json('conocimientos_tecnicos.json')),'Respuestas técnicas y límites de versión.'),
            ('Criaturas y exploración','conocimientos_mundo.json',len(leer_json('conocimientos_mundo.json')),'Referencias sobre Warden, Breeze, ajolotes y otros temas.'),
            ('Recomendaciones','conocimientos_recomendaciones.json',len(leer_json('conocimientos_recomendaciones.json')),'Propuestas editoriales respaldadas por guías.'),
            ('Consultas guiadas','conocimientos_guiados.json',len(leer_json('conocimientos_guiados.json')),'Dimensiones, brújula, minería y tolvas.'),
            ('Tablas por familias','juego.py',sum(f['id_respuesta'].startswith(('receta-','material-')) for f in bot.filas),'Registros generados por código a partir de patrones de herramientas y materiales.'),
            ('Recetario de cuadrícula','recetario.py',len(bot.recetario.registros),'Una variante por producto del catálogo Java 1.21.1; no todas las variantes ni todas las versiones.'),
            ('Fichas estructuradas','fuentes_ampliadas/registros_datos.json',len(leer_json('fuentes_ampliadas/registros_datos.json')),'Propiedades y recuentos derivados de tablas del juego.'),
            ('Fragmentos de la Wiki','fuentes_ampliadas/registros_wiki.json',len(leer_json('fuentes_ampliadas/registros_wiki.json')),'Un artículo puede aportar varios fragmentos; se conserva su revisión.'),
            ('Guías oficiales','fuentes_ampliadas/registros_oficiales.json',len(leer_json('fuentes_ampliadas/registros_oficiales.json')),'Extractos breves de artículos oficiales; no son artículos completos.'),
        ]
        total = sum(g[2] for g in grupos)
        assert total == len(bot.filas), 'El desglose no coincide con el motor.'
        assert len(bot.indices) == len(bot.filas), 'Hay identificadores activos repetidos.'
        preparados = {f['id_respuesta']:f for f in tablas['corpus_espanol_preparado.csv']}
        originales = {f['id_pregunta']:f for f in tablas['preguntas_arqade.csv']}
        ejemplos = []
        elegidas = set()
        for respuesta in tablas['respuestas.csv']:
            if respuesta['estado_revision'] == 'borrador_con_fuente' or respuesta['intencion'] in elegidas:
                continue
            traduccion = preparados[respuesta['id_respuesta']]
            original = originales[respuesta['id_pregunta']]
            ejemplos.append({'tipo':'muestra del foro; copia para exposición, no registro nuevo',
                             'id_pregunta':respuesta['id_pregunta'],'intencion':respuesta['intencion'],
                             'topico':traduccion['topico'],'utterance_original':original['utterance'],
                             'utterance_es':traduccion['utterance_es'],'consulta_es':traduccion['consulta_es'],
                             'palabras_clave_es':traduccion['palabras_clave_es'],'id_frase':traduccion['id_frase'],
                             'id_respuesta':respuesta['id_respuesta'],'respuesta_es':respuesta['respuesta_es'],
                             'estado_revision':respuesta['estado_revision'],'version_minecraft':respuesta['version_minecraft'],
                             'url_pregunta':original['url'],'autor_pregunta':original['autor'],'licencia_pregunta':original['licencia'],
                             'url_respuesta_fuente':respuesta['url_respuesta_fuente'],
                             'autor_respuesta_fuente':respuesta['autor_respuesta_fuente'],'licencia_respuesta_fuente':respuesta['licencia_respuesta_fuente']})
            elegidas.add(respuesta['intencion'])
        assert all(x['id_respuesta'] in bot.indices for x in ejemplos)
        trazas = []
        for pregunta in ['¿Cómo hago un pico de diamante?','¿Y uno de piedra?','¿Cuántos biomas hay en Java 26.1?']:
            resultado = bot.responder(pregunta)
            fila = bot.filas[bot.indices[resultado.id_respuesta]] if resultado.id_respuesta in bot.indices else None
            trazas.append({'pregunta':pregunta,'consulta_con_contexto':bot._consulta_actual,
                           'id_respuesta_elegido':resultado.id_respuesta,'estado':resultado.estado,
                           'intencion':fila['intencion'] if fila else resultado.intencion,'respuesta':resultado.texto,
                           'fuentes':list(dict.fromkeys([f for f in [resultado.fuente,*resultado.fuentes] if f])),
                           'generacion_ollama':False,'memoria':'SQLite temporal :memory:'})
        por_intencion = dict(sorted(Counter(f['intencion'] for f in bot.filas).items()))
        tipos_foro = dict(Counter(f['tipo_respuesta'] for f in bot.filas if f['origen']=='corpus_arqade'))
        manifiesto = {'fecha_utc':datetime.now(timezone.utc).isoformat(),'alcance':'Guía de la estructura actual; no constituye rúbrica de calificación.',
                      'csv':archivos,'registros_activos':len(bot.filas),'desglose_activo':[dict(grupo=g[0],archivo=g[1],registros=g[2],descripcion=g[3]) for g in grupos],
                      'intenciones_iniciales':dict(Counter(f['intencion'] for f in tablas['corpus_aprobado.csv'])),
                      'etiquetas_activas':por_intencion,'tipos_respuestas_foro_activo':tipos_foro,
                      'wiki':leer_json('fuentes_ampliadas/procedencia_wiki.json'),
                      'validaciones':{'desglose_coincide_motor':total==len(bot.filas),'ids_activos_unicos':len(bot.indices)==len(bot.filas),'muestras_vinculadas':len(ejemplos)},
                      'nota':'6124 registros no significa 6124 preguntas raspadas ni 6124 respuestas verificadas manualmente. Hay fragmentos, fichas, recetas, aclaraciones y síntesis.'}
        guardar('inventario_corpus.json',manifiesto)
        guardar('ejemplos_anotados.json',ejemplos)
        guardar('traza_consultas.json',trazas)
        construir_guia(manifiesto,ejemplos,trazas)
        print(json.dumps({'registros_activos':len(bot.filas),'muestras':len(ejemplos),'etiquetas_activas':len(por_intencion),'tipos_foro':tipos_foro,'guia':'presentacion/guia_corpus.html'},ensure_ascii=False))
    finally:
        bot.memoria.conexion.close()


def construir_guia(m, ejemplos, trazas):
    contenido = ['''<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Guía de exposición del corpus de Minecraft</title>
<style>body{font:16px/1.65 system-ui,sans-serif;color:#24362a;background:#f8faf6;max-width:1080px;margin:35px auto;padding:0 24px}h1{font-size:2.2rem;line-height:1.15}h2{margin-top:2.5rem}h3{margin-top:1.7rem}a{color:#285b3a;overflow-wrap:anywhere}nav{display:flex;flex-wrap:wrap;gap:15px;border-block:1px solid #d7dfd1;padding:16px 0}table{border-collapse:collapse;width:100%;background:white}td,th{padding:10px 12px;text-align:left;vertical-align:top;border-bottom:1px solid #d7dfd1}th{background:#e8efdf}pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#edf2e8;padding:16px;border-radius:8px;font:14px/1.55 ui-monospace,monospace}code{overflow-wrap:anywhere}details{border:1px solid #d7dfd1;border-radius:8px;padding:12px 16px;margin:12px 0;background:white}summary{cursor:pointer;font-weight:600}.dato{font-size:1.7rem;font-weight:700}.tarjetas{display:flex;flex-wrap:wrap;gap:20px}.tarjetas>div{flex:1;min-width:150px;background:white;padding:16px;border:1px solid #d7dfd1;border-radius:8px}.nota{border-left:4px solid #819d60;padding-left:14px}.pasos{display:flex;gap:8px;flex-wrap:wrap;padding:0;list-style:none}.pasos li{padding:10px;background:#e8efdf;border-radius:6px}.guion{background:white;padding:20px;border:1px solid #d7dfd1;border-radius:8px}button,input,select{font:inherit;padding:8px;border:1px solid #a4b699;border-radius:5px}button{cursor:pointer;background:#e8efdf}label{display:inline-block;margin:8px 12px 8px 0}@media(max-width:650px){body{padding:0 14px}table{font-size:13px}td,th{padding:7px}h1{font-size:1.7rem}}@media print{body{background:white;max-width:none;margin:0}nav,button,input,select{display:none}details{break-inside:avoid}h2,h3{break-after:avoid}a{color:black}}</style>
<h1>Cómo mostrar la estructura del corpus</h1><p>Compañero Minecraft. Guía de exposición basada en los archivos reales del proyecto, revisada el 3 de diciembre de 2026.</p>
<nav><a href="#recorrido">Qué abrir</a><a href="#datos">Qué datos hay</a><a href="#campos">Campos</a><a href="#muestras">Ejemplos reales</a><a href="#flujo">Una pregunta por dentro</a><a href="#memoria">Memoria</a><a href="#guion">Guion oral</a><a href="#preguntas">Preguntas del profesor</a></nav>
<p class="nota">La investigación con cuatro firmas y la revisión del proyecto son evidencias distintas. Esta guía explica el proyecto; no asigna puntos ni inventa criterios de una rúbrica que todavía no se ha proporcionado.</p>''']
    contenido.append(f'<div class="tarjetas"><div><div class="dato">{m["csv"][0]["filas"]:,}</div>Títulos originales de Arqade</div><div><div class="dato">{m["registros_activos"]:,}</div>Registros activos heterogéneos</div><div><div class="dato">{m["wiki"]["articulos"]}</div>Artículos de Wiki recopilados</div></div>')
    contenido += ['''<h2 id="recorrido">1. Qué abrir y en qué orden</h2>
<p>Desde la carpeta <code>GithubCorpusChatbot</code>, abre la aplicación y esta guía. En VS Code también puedes usar <code>code .</code> desde la terminal. Los enlaces siguientes apuntan a los archivos locales del repositorio; los CSV pueden descargarse o abrirse en el editor.</p>
<table><tr><th>Orden</th><th>Archivo o carpeta</th><th>Qué explicar</th></tr>''']
    rutas = [
        ('1','app.py','Muestra primero una receta, un cambio de material y una respuesta con fuente. Es la interfaz, no el corpus.'),
        ('2','preguntas_arqade.csv','Enseña un título original en inglés con tópico, ID, autor, URL y licencia. Son títulos, no 5000 respuestas completas.'),
        ('3','corpus_anotado.csv','Muestra la intención preliminar y las palabras clave. La anotación automática necesitó revisión.'),
        ('4','corpus_aprobado.csv','Explica la selección por alcance y las decisiones de revisión.'),
        ('5','corpus_espanol_preparado.csv','Muestra utterance_es, consulta_es, palabras_clave_es e id_respuesta.'),
        ('6','respuestas.csv','Busca el mismo id_respuesta: consulta cubierta, respuesta, tipo, versión y fuentes.'),
        ('7','fuentes_ampliadas','Explica que la Wiki y las fichas amplían el conocimiento; no todas las entradas vienen del foro.'),
        ('8','conocimientos_recomendaciones.json','Muestra una síntesis de recomendaciones y su procedencia.'),
        ('9','chatbot.py','Señala la carga de archivos, reglas, recuperación TF-IDF, árbol de tópico y decisión de usar IA.'),
        ('10','memoria.py','Muestra el esquema de SQLite, sin abrir conversaciones privadas.'),
        ('11','evaluaciones/informe_2026-12-03.html','Presenta ejemplos de fallos detectados, correcciones y límites de la evaluación.'),
    ]
    for orden,ruta,explicacion in rutas:
        contenido.append(f'<tr><td>{orden}</td><td>{enlace(ruta)}</td><td>{e(explicacion)}</td></tr>')
    contenido.append('''</table><p>No necesitas abrir todos los archivos durante la explicación. Para un recorrido breve utiliza los pasos 1, 2, 5, 6, 7, 9 y 10.</p>
<h2 id="datos">2. Del raspado inicial al corpus que utiliza el motor</h2>
<p>La siguiente secuencia corresponde al corpus inicial de Arqade. Las ampliaciones posteriores entran por otra ruta.</p>
<table><tr><th>Etapa</th><th>Archivo</th><th>Filas</th><th>Interpretación</th></tr>''')
    descripciones = ['Colección original de títulos únicos.','Selección y etiquetas automáticas preliminares.','Los mismos candidatos, con decisiones de revisión.','Títulos admitidos por alcance.','Traducciones y anotaciones en español.','Consultas conservadas después de revisar contexto.','Respuestas y aclaraciones preparadas; una está en borrador y no se activa.']
    for archivo,descripcion in zip(m['csv'],descripciones):
        contenido.append(f'<tr><td>{e(descripcion)}</td><td>{enlace(archivo["archivo"])}</td><td>{archivo["filas"]}</td><td>{"Histórico de preparación" if archivo["archivo"] not in {"corpus_espanol_preparado.csv","respuestas.csv"} else "Leído por el motor actual"}</td></tr>')
    contenido.append('''</table><p>819 candidatos no significan 819 respuestas aprobadas. De los 353 títulos aprobados se conservaron 344 consultas tras revisar el contexto. En <code>respuestas.csv</code> hay 344 filas, pero el motor excluye un borrador y utiliza 343.</p>
<p>Los scripts de preparación son <code>recolectar.py</code>, <code>revisar_corpus.py</code>, <code>revisar_contexto.py</code>, <code>preparar_espanol.py</code> y <code>preparar_respuestas.py</code>. Son evidencias del proceso; no hay que ejecutarlos durante la exposición ni sobrescribir datos para mostrarla.</p>
<h3>Desglose de la base activa</h3><table><tr><th>Grupo</th><th>Registros</th><th>Origen en el proyecto</th><th>Qué contiene</th></tr>''')
    for g in m['desglose_activo']:
        contenido.append(f'<tr><td>{e(g["grupo"])}</td><td>{g["registros"]}</td><td>{enlace(g["archivo"])}</td><td>{e(g["descripcion"])}</td></tr>')
    contenido.append(f'</table><p><strong>Total comprobado contra el motor: {m["registros_activos"]}.</strong> No son {m["registros_activos"]} frases raspadas independientes ni respuestas verificadas una por una. También hay fichas, fragmentos, recetas generadas por tablas y aclaraciones.</p>')
    contenido.append(f'<p>En las 343 filas activas del foro hay {m["tipos_respuestas_foro_activo"].get("informativa",0)} respuestas informativas y {m["tipos_respuestas_foro_activo"].get("aclaracion",0)} aclaraciones. Una aclaración sirve para gestionar la conversación, pero no debe presentarse como una respuesta factual completa.</p>')
    contenido.append('''<h3>Qué está recopilado y qué está activado</h3><p><code>fuentes_complementarias/arqade_aceptadas.json</code> conserva publicaciones adicionales; su mera descarga no las activa todas. Las cinco síntesis complementarias sí están incorporadas. La Wiki aporta fragmentos de artículos, y las tablas de PrismarineJS aportan propiedades y recetas: no son mensajes de un foro.</p>
<p>Los originales de la ampliación permanecen en <code>data/wiki_es/</code>, <code>data/guias_oficiales/</code> y <code>data/idiomas_fuente/</code>. Esas carpetas no se publican en Git. Los fragmentos y fichas preparados sí están en <code>fuentes_ampliadas/</code>.</p>
<h2 id="campos">3. Tópico, intención, utterance y palabras clave</h2>
<table><tr><th>Concepto</th><th>Dónde aparece</th><th>Cómo explicarlo</th></tr>
<tr><td>Tópico</td><td><code>topico</code></td><td>El área general: Minecraft Java, inicialmente supervivencia.</td></tr>
<tr><td>Intención</td><td><code>intencion</code></td><td>Lo que busca el usuario: fabricar, explorar, obtener recursos o resolver un problema.</td></tr>
<tr><td>Utterance</td><td><code>utterance</code> y <code>utterance_es</code></td><td>La frase concreta del usuario. La primera conserva el título original; la segunda, su traducción.</td></tr>
<tr><td>Consulta preparada</td><td><code>consulta_es</code> / <code>consulta_cubierta</code></td><td>La formulación preparada y la pregunta que cubre una respuesta.</td></tr>
<tr><td>Palabras clave</td><td><code>palabras_clave_es</code></td><td>Ayudan a buscar y anotar; no deciden por sí solas el significado.</td></tr>
<tr><td>Entidades</td><td>Vocabulario de <code>juego.py</code> y catálogos de nombres</td><td>Objetos, materiales o criaturas, como pico y piedra. No se afirma que el CSV histórico tenga una columna «entidades» si no existe.</td></tr>
<tr><td>Relación consulta-respuesta</td><td><code>id_respuesta</code></td><td>Une la consulta preparada con la fila de respuesta; no se unen por la posición de la fila.</td></tr>
<tr><td>Procedencia</td><td>URL, autor, licencia, versión y revisión</td><td>Permite comprobar de dónde salió el contenido y a qué condiciones se refiere. Autor de pregunta y autor de respuesta no son lo mismo.</td></tr>
</table><p>Al cargar los datos, el motor convierte distintos formatos a campos comunes, como <code>consulta_cubierta</code>, <code>claves</code>, <code>respuesta_es</code>, <code>intencion</code>, <code>origen</code> y fuentes. No todos los JSON tienen las mismas columnas del CSV original.</p>
<h3>Intenciones iniciales y etiquetas actuales</h3><p>El corpus aprobado inicial contiene 11 intenciones. Las ampliaciones incorporan etiquetas adicionales, por ejemplo datos del juego y consultas de enciclopedia; no se afirma que la base actual tenga únicamente las 11 iniciales.</p>
<details><summary>Ver etiquetas activas y cantidades</summary><table><tr><th>Etiqueta</th><th>Registros</th></tr>''')
    for intencion,cantidad in m['etiquetas_activas'].items():
        contenido.append(f'<tr><td><code>{e(intencion)}</code></td><td>{cantidad}</td></tr>')
    contenido.append('''</table></details><h2 id="muestras">4. Ejemplos reales anotados y enlazados</h2><p>Son copias de filas del proyecto para facilitar la exposición; no se añaden al corpus ni al recuento.</p>
<label>Buscar <input id="busqueda" placeholder="pico, aldeano, portal…"></label><label>Intención <select id="intencion"><option value="">Todas</option>''')
    for intencion in sorted({x['intencion'] for x in ejemplos}):
        contenido.append(f'<option>{e(intencion)}</option>')
    contenido.append('</select></label><p id="cantidad"></p><div id="muestras-datos">')
    for x in ejemplos:
        contenido.append(f'<details class="muestra" data-intencion="{e(x["intencion"])}"><summary>{e(x["consulta_es"])} — {e(x["intencion"])}</summary><pre>{e(json.dumps(x,ensure_ascii=False,indent=2))}</pre><p><a href="{e(x["url_pregunta"])}">Publicación original (requiere internet)</a></p></details>')
    contenido.append('''</div><script>function filtrar(){const q=document.getElementById('busqueda').value.toLocaleLowerCase();const i=document.getElementById('intencion').value;let n=0;document.querySelectorAll('.muestra').forEach(d=>{d.hidden=!!((i&&d.dataset.intencion!==i)||(q&&!d.textContent.toLocaleLowerCase().includes(q)));if(!d.hidden)n++});document.getElementById('cantidad').textContent=n+' ejemplos visibles'}document.getElementById('busqueda').addEventListener('input',filtrar);document.getElementById('intencion').addEventListener('change',filtrar);filtrar();</script>
<h2 id="flujo">5. Seguir una pregunta hasta su respuesta</h2><ol class="pasos"><li>Mensaje</li><li>Normalización y contexto</li><li>Reglas y memoria</li><li>Datos o recuperación</li><li>Respuesta directa o IA local</li><li>Fuentes e imágenes</li><li>Guardar turno</li></ol>
<p>TF-IDF compara palabras y caracteres. El árbol propone una etiqueta para desempatar candidatos relacionados; no redacta la explicación ni garantiza que sea verdadera. Ollama puede redactar con referencias locales cuando se necesita; no responde todas las consultas y no sustituye el corpus.</p>
<p>Estas trazas se ejecutaron con el motor real, sin modelo generativo y con SQLite temporal para no modificar tu historial. Sirven para explicar el flujo, no como evaluación independiente.</p>''')
    for traza in trazas:
        contenido.append(f'<details><summary>{e(traza["pregunta"])}</summary><pre>{e(json.dumps(traza,ensure_ascii=False,indent=2))}</pre></details>')
    contenido.append('''<p>Las recetas de los dos primeros ejemplos se generan desde tablas de <code>juego.py</code>; no son frases extraídas del foro. El cambio a piedra conserva la intención y sustituye el material. El ejemplo de biomas procede de fichas calculadas y expresa su versión.</p>
<h3>Relación con la materia</h3><p>Las funciones de normalización permiten transformar texto; <code>map</code> y <code>filter</code> se usan para transformar y seleccionar registros; los predicados combinan condiciones; y la recursividad permite resolver varias preguntas explícitas por separado. <code>temas_aplicados.md</code> localiza ejemplos. Es una aplicación híbrida en Python: no se presenta como un motor Prolog ni como un programa puramente funcional.</p><h2 id="memoria">6. Corpus, historial y aprendizaje personal</h2><table><tr><th>Parte</th><th>Ubicación</th><th>Qué hace</th></tr>
<tr><td>Conocimiento documental</td><td>CSV, JSON y tablas de código</td><td>Información compartida que consulta el motor.</td></tr>
<tr><td>Historial y contexto</td><td>Tablas SQLite <code>chats</code> y <code>turnos</code></td><td>Conserva las conversaciones y permite retomarlas.</td></tr>
<tr><td>Datos enseñados</td><td>Tabla <code>conocimientos</code></td><td>Recuerda datos de la partida marcados como enseñados por el usuario.</td></tr>
<tr><td>Retroalimentación</td><td>Tabla <code>expresiones</code></td><td>Asocia una forma útil de preguntar con una respuesta disponible.</td></tr></table>
<p>El archivo real es <code>data/memoria.sqlite3</code>. Está excluido de Git. Para exponer la estructura basta mostrar <code>memoria.py</code> o una demostración temporal: no necesitas publicar conversaciones. El enlace del espacio identifica una memoria del navegador; no equivale a una cuenta con contraseña.</p>
<p><strong>Preguntar no reentrena automáticamente el modelo.</strong> Más historial no significa más hechos verificados. El árbol se ajusta al cargar el corpus; las memorias personales se consultan aparte.</p>
<h2>7. Fuentes, versiones y licencias</h2><ul>
<li>Arqade: URL, ID y licencia de cada publicación; no todas las publicaciones tienen la misma licencia.</li>
<li>Wiki en español: revisión concreta y atribución colectiva. La API declaró CC BY-NC-SA 3.0; consulta los créditos.</li>
<li>PrismarineJS: datos estructurados, con versión de juego. Los nombres y recursos de Mojang conservan sus derechos propios.</li>
<li>Guías oficiales: extractos breves, no artículos completos ni permisos de reutilización ilimitados.</li>
<li>Chunkbase: enlace de consulta con semilla y plataforma; el chatbot no calcula ni verifica por sí mismo todas las coordenadas de una semilla.</li></ul>''')
    contenido.append('<p>Créditos para mostrar: '+', '.join(enlace(r) for r in ['fuentes_ampliadas/CREDITOS.md','fuentes_complementarias/README.md','catalogo_juego/CREDITOS.md','assets/minecraft/CREDITOS.md'])+'.</p>')
    contenido.append('''<h2 id="guion">8. Guion oral de 8 a 10 minutos</h2><div class="guion">
<h3>Inicio y demostración (2 minutos)</h3><p>«Mi proyecto es un chatbot de Minecraft. Se puede escribir libremente y responde con información de un corpus local. Primero voy a mostrar una receta y luego cambiar el material para comprobar que mantiene el contexto. Las fuentes aparecen debajo de la respuesta.»</p>
<h3>Origen y selección (2 minutos)</h3><p>«La primera colección tenía 5000 títulos de preguntas de Arqade. No eran 5000 respuestas. De ahí se seleccionaron 819 candidatos para anotar y se aprobaron 353 por alcance. Después de revisar contexto quedaron 344 consultas preparadas; una respuesta sigue en borrador, por lo que se activan 343 registros del foro.»</p>
<h3>Campos y relación (2 minutos)</h3><p>«Aquí está la frase original, su traducción, la intención y las palabras clave. El campo id_respuesta conecta esta consulta con su respuesta. También se guardan la fuente, la versión y la licencia. Las palabras clave ayudan a buscar, pero no bastan para entender toda la pregunta.»</p>
<h3>Ampliaciones y motor (2 minutos)</h3><p>«La base se amplió con recetas, fichas del juego, recomendaciones y fragmentos de la Wiki. Por eso el total activo es mayor, pero no significa que todo sea raspado de foros. Las reglas atienden casos claros; si hace falta se recuperan documentos y el modelo local puede redactar con esas referencias.»</p>
<h3>Memoria y límites (1 a 2 minutos)</h3><p>«El historial se guarda aparte en SQLite. Recordar dónde está mi base no equivale a entrenar otra vez la IA. También registré pruebas y errores corregidos. El chatbot funciona sin internet después de instalarlo, aunque abrir las fuentes externas sí requiere conexión. Todavía puede no tener información suficiente para alguna consulta.»</p>
</div><h2 id="preguntas">9. Preguntas que pueden hacerte</h2><details><summary>¿Dónde están el tópico, las frases y las palabras clave?</summary><p>En los CSV del corpus original y preparado. Abre un ejemplo en la sección 4 para señalar los nombres reales de los campos.</p></details>
<details><summary>¿Todo lo que descargaste está siendo utilizado?</summary><p>No. Hay material inicial, descartes, borradores y publicaciones pendientes. El motor utiliza la base activa descrita en el desglose, no todos los archivos descargados indiscriminadamente.</p></details>
<details><summary>¿El chatbot es un árbol de decisión?</summary><p>Es un sistema híbrido: reglas, recuperación, datos estructurados y un modelo local opcional. El árbol apoya la clasificación del tópico; no genera todas las respuestas.</p></details>
<details><summary>¿Cómo compruebas que no inventa?</summary><p>Se conservan fuentes y versiones, se usan respuestas directas para datos claros y se descartan ciertas generaciones sin respaldo. Eso reduce errores, pero no demuestra que toda respuesta sea verdadera. Se muestran también las limitaciones y fallos de las pruebas.</p></details>
<details><summary>¿Qué subiste a GitHub y qué permanece local?</summary><p>Se publican código, corpus preparado, créditos, recursos necesarios y evaluaciones sintéticas. Los originales de data/, las conversaciones SQLite y los pesos de Ollama quedan fuera. El historial personal no debe formar parte del repositorio.</p></details>
<details><summary>¿La investigación de cuatro firmas es la rúbrica de este proyecto?</summary><p>No se ha confirmado eso. Esta guía presenta funcionamiento y estructura; los criterios finales de calificación del proyecto deben contrastarse con la rúbrica que entregue el profesor.</p></details>
<h2>10. Antes de exponer</h2><ol><li>Abre la carpeta correcta: GithubCorpusChatbot.</li><li>Ejecuta <code>python -m streamlit run app.py</code> y prueba una conversación breve.</li><li>Abre esta guía y deja a mano los CSV y JSON que vas a señalar.</li><li>Usa un chat de demostración, sin datos personales.</li><li>Explica primero lo que funciona directamente; indica que Ollama puede tardar.</li><li>Conserva una copia local: GitHub no incluye tu memoria ni los modelos instalados.</li></ol>
<p>Archivos de apoyo: <a href="inventario_corpus.json">Inventario calculado y hashes</a>, <a href="ejemplos_anotados.json">Muestras anotadas</a> y <a href="traza_consultas.json">Trazas del motor</a>. Para regenerarlos: <code>python preparar_presentacion_corpus.py</code>. Esta orden no descarga páginas ni modifica conversaciones reales.</p>
</html>''')
    (SALIDA/'guia_corpus.html').write_text('\n'.join(contenido),encoding='utf-8')


if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    principal()
