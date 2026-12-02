"""Convierte fuentes descargadas en registros con procedencia y versión."""
import json
import re
import tarfile
from collections import Counter
from pathlib import Path
from urllib.parse import quote

BASE = Path(__file__).parent
SALIDA = BASE / 'fuentes_ampliadas'


def guardar(nombre, datos):
    (SALIDA / nombre).write_text(json.dumps(datos, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def preparar_datos():
    SALIDA.mkdir(exist_ok=True)
    archivo = tarfile.open(BASE / 'data/minecraft-data-3.117.0.tgz')
    def leer(version, nombre):
        return json.load(archivo.extractfile(f'package/minecraft-data/data/pc/{version}/{nombre}.json'))
    idioma = json.loads((BASE / 'data/idiomas_fuente/es_mx.json').read_text(encoding='utf-8'))
    items = leer('26.1', 'items')
    por_id = {x['id']: x for x in items}
    def nombre(x, tipo='item'):
        return idioma.get(f'{tipo}.minecraft.{x["name"]}', idioma.get(f'block.minecraft.{x["name"]}', x['displayName']))
    registros = []
    nombres = {}
    for tipo in ['items', 'blocks', 'foods', 'enchantments', 'biomes', 'entities']:
        datos = leer('26.1', tipo)
        guardar(tipo + '.json', datos)
        for x in datos:
            n = nombre(x, {'biomes':'biome','entities':'entity','enchantments':'enchantment'}.get(tipo, 'item'))
            nombres[x['name']] = n
            texto = []
            etiquetas = ''
            if tipo == 'items':
                texto = [f'Se apila hasta {x["stackSize"]} unidad(es).']
                if 'maxDurability' in x:
                    texto += [f'Durabilidad base: {x["maxDurability"]} puntos.']
                etiquetas = 'apilar pila stack durabilidad usos'
            elif tipo == 'blocks':
                texto = [f'Dureza: {x["hardness"]}.', f'Resistencia a explosiones: {x["resistance"]}.', f'Emite luz de nivel {x["emitLight"]}.']
                if x.get('drops'):
                    caidas = [nombre(por_id[i]) for i in x['drops'] if i in por_id]
                    if caidas:
                        texto += ['El catálogo registra como posibles objetos soltados: ' + ', '.join(caidas) + '. Las condiciones de herramientas, encantamientos y botín no están completas en esta ficha.']
                etiquetas = 'bloque dureza resistencia explosiones luz iluminacion suelta gotas drops'
            elif tipo == 'foods':
                texto = [f'Restaura {x["foodPoints"]:g} puntos de hambre ({x["foodPoints"]/2:g} iconos de comida).', f'Saturación aportada: {x["saturation"]:g}. No implica que sea seguro o recomendable en todas las situaciones.']
                etiquetas = 'comida alimento hambre saturacion restaura recupera alimenta'
            elif tipo == 'enchantments':
                texto = [f'Nivel máximo normal: {x["maxLevel"]}.']
                if x.get('exclude'):
                    texto += ['El catálogo lo marca incompatible con: ' + ', '.join(idioma.get('enchantment.minecraft.'+e, e.replace('_',' ')) for e in x['exclude']) + '.']
                etiquetas = 'encantamiento nivel maximo incompatibles incompatibilidad combinar'
            elif tipo == 'biomes':
                texto = [f'Dimensión registrada: {x["dimension"]}.', f'Temperatura interna del bioma: {x["temperature"]}; no es una medida en grados Celsius.', 'Tiene precipitación según el registro.' if x['has_precipitation'] else 'No tiene precipitación según el registro.']
                etiquetas = 'bioma dimension temperatura lluvia precipitacion'
            else:
                texto = [f'Anchura de la entidad: {x["width"]} bloques.', f'Altura de la entidad: {x["height"]} bloques. Estas medidas no describen su salud, daño ni comportamiento.']
                etiquetas = 'entidad criatura ancho altura dimensiones tamano'
            registros.append({'id': f'ficha-{tipo}-{x["name"]}', 'consulta': f'Datos de {n}: {etiquetas}',
                              'claves': f'{n} {x["name"].replace("_", " ")} {x["displayName"]} {etiquetas}',
                              'respuesta': f'{n} — datos de Java 26.1:\n' + '\n'.join(texto),
                              'fuentes': [f'https://github.com/PrismarineJS/minecraft-data/blob/master/data/pc/26.1/{tipo}.json'],
                              'version': 'Ficha estructurada Java 26.1, minecraft-data 3.117.0. No extrapolar a otras versiones o Bedrock.',
                              'intencion': 'datos_del_juego'})
    for version in ['1.21.1', '1.21.11', '26.1']:
        # 1.21.1 utiliza la tabla heredada de 1.20.5, según dataPaths.
        v = version if version != '1.21.1' else '1.20.5'
        biomas = leer(v, 'biomes')
        cuentas = Counter(x['dimension'] for x in biomas if x['name'] != 'the_void')
        registros.append({'id':'biomas-cantidad-'+version,'consulta':'Cuántos biomas hay en Minecraft Java '+version,
                          'claves':'bioma biomas cuantos cantidad numero total mundo overworld superficie nether end',
                          'respuesta': f'En Java {version}, el catálogo registra {len(biomas)} biomas contando The Void (El Vacío), que no se genera como bioma normal. Sin contarlo, son {sum(cuentas.values())} biomas: {cuentas["overworld"]} del Overworld, {cuentas["nether"]} del Nether y {cuentas["end"]} del End.\n\nEsto cuenta tipos de bioma, no cuántas zonas aparecen en tu semilla. El total puede cambiar según la versión, la edición y los mods.',
                          'fuentes':[f'https://github.com/PrismarineJS/minecraft-data/blob/master/data/pc/{v}/biomes.json'],
                          'version':'Recuento calculado del catálogo de Java '+version+'. No es un recuento universal de todas las versiones.', 'intencion':'explorar_mundo'})
    guardar('nombres.json', nombres)
    guardar('registros_datos.json', registros)
    print('Fichas estructuradas:', len(registros))


def preparar_wiki():
    fuente = json.loads((BASE / 'data/wiki_es/paginas.json').read_text(encoding='utf-8'))
    registros = []
    paginas = {p['pageid']:p for p in fuente['paginas']}.values()
    for p in paginas:
        titulo = p['title']
        url = p.get('fullurl') or 'https://es.minecraft.wiki/w/' + quote(titulo.replace(' ', '_'))
        revision = p.get('revisions', [{}])[0]
        seccion = 'Introducción'
        trozos = re.split(r'(?m)^\s*(={2,6})\s*(.*?)\s*\1\s*$', p['extract'])
        partes = [(seccion, trozos[0])]
        partes += [(trozos[i+1],trozos[i+2]) for i in range(1,len(trozos)-2,3)]
        numero = 0
        for encabezado, contenido in partes:
            if re.search(r'(?i)galer[ií]a|referencias|v[eé]ase|navegaci[oó]n|historial|curiosidades|trivia|problemas|errores', encabezado):
                continue
            parrafos = [re.sub(r'\s+', ' ', q).strip() for q in contenido.split('\n\n')]
            actual = ''
            bloques = []
            for q in parrafos:
                if len(q) < 35:
                    continue
                if len(actual) + len(q) > 1200 and actual:
                    bloques.append(actual); actual = ''
                # Los párrafos extensos se dividen en frases para conservar unidades útiles.
                for frase in re.split(r'(?<=[.!?])\s+', q):
                    if len(actual)+len(frase)>1400 and actual:
                        bloques.append(actual);actual=''
                    actual += (' ' if actual else '')+frase
            if actual:
                bloques.append(actual)
            for bloque in bloques[:5]:
                numero += 1
                registros.append({'id':f'wiki-es-{p["pageid"]}-{numero}', 'consulta': titulo + ' — ' + encabezado,
                                  'claves': titulo+' '+encabezado+' '+bloque[:350], 'respuesta':bloque,
                                  'fuentes':[url + ('?oldid='+str(revision['revid']) if revision.get('revid') else '')],
                                  'version':'Minecraft Wiki en español; revisión '+str(revision.get('revid',''))+' de '+revision.get('timestamp','fecha no especificada')+'. Puede describir versiones históricas. No confirma vigencia en tu versión.',
                                  'intencion':'consulta_enciclopedia',
                                  'titulo_wiki':titulo,
                                  'atribuciones':[{'autor':'Colaboradores de Minecraft Wiki en español','url_autor':url+'?action=history','url':url,'licencia':fuente['derechos']['text'],'sitio':'Minecraft Wiki'}]})
    guardar('registros_wiki.json', registros)
    guardar('titulos_busqueda.json', sorted({r['titulo_wiki'] for r in registros}))
    guardar('procedencia_wiki.json', {'fecha':fuente['fecha'],'derechos':fuente['derechos'],'articulos':len(list({p['pageid'] for p in fuente['paginas']})),'fragmentos':len(registros)})
    print('Fragmentos de Wiki:',len(registros))


def preparar_oficiales():
    from bs4 import BeautifulSoup
    carpeta = BASE / 'data/guias_oficiales'
    if not (carpeta / 'indice.json').is_file():
        return
    registros = []
    for fuente in json.loads((carpeta / 'indice.json').read_text(encoding='utf-8')):
        soup = BeautifulSoup((carpeta / (fuente['tema']+'.html')).read_text(encoding='utf-8'), 'html.parser')
        titulo = soup.h1.get_text(' ',strip=True) if soup.h1 else fuente['tema']
        texto = ' '.join(p.get_text(' ',strip=True) for p in soup.select('.article-text p'))
        # Se distribuye solo un extracto breve de cada guía oficial, no el artículo completo.
        extracto = ' '.join(texto.split()[:180])
        if len(extracto)<100:
            continue
        registros.append({'id':'oficial-'+fuente['tema'],'consulta':titulo,'claves':titulo+' '+extracto[:350],
                          'respuesta':extracto+'\n\nExtracto de la guía oficial; consulta la fuente para el artículo completo.',
                          'fuentes':[fuente['url']],'version':'Guía oficial recopilada el 2 de diciembre de 2026; puede describir mecánicas históricas. Extracto de hasta 180 palabras.',
                          'intencion':'consulta_guia_oficial'})
    guardar('registros_oficiales.json', registros)
    print('Extractos oficiales:', len(registros))


if __name__ == '__main__':
    preparar_datos()
    preparar_wiki()
    preparar_oficiales()
