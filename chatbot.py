"""Chatbot de consultas de Minecraft Java Edition para la terminal."""
import argparse
import csv
import difflib
import hashlib
import json
import re
import sys
import unicodedata
from dataclasses import asdict, dataclass, fields
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlencode

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.tree import DecisionTreeClassifier

from memoria import Memoria
from mapas import enlace_chunkbase
from juego import Vocabulario, conocimientos, es_receta, es_fragmento_material, resolver_receta
from recetario import Recetario
from recomendaciones import recomendacion
from enciclopedia import Enciclopedia
from consultas_guiadas import guia_aplicable
from reglas_chat import PATRON_VERSION, es_afirmacion_util, es_seguimiento, es_version, extraer_ensenanza, regla_ajena, respuesta_ajena, separar_preguntas, texto_simple

BASE = Path(__file__).resolve().parent
REVISION_MOTOR = 'evaluacion-conversacion-2026-12-03'
SINONIMOS = {
    r'\b(?:netherite|neterita)\b': 'netherita',
    r'\blapis\s+lazuli\b': 'lapislazuli',
    r'\belitras?\b': 'elitros', r'\balas\b': 'elitros',
    r'\b(?:volar|vuelo|volando|bolar)\b': 'volar',
    r'\b(?:enchant|enchants)\b': 'encantamiento',
    r'\binfinito\b': 'infinidad',
    r'\b(?:quitar|quito|quitarle|eliminar|eliminarle)\b': 'quitar',
    r'\b(?:asusta|asustan|miedo|temen)\b': 'miedo',
    r'\b(?:entrar|entren|entran|entrando)\b': 'entrar',
    r'\b(?:bebes|crias)\b': 'reproduccion',
    r'\b(?:reproduccion|reproducir)\b': 'reproducir',
    r'\bvillagers?\b': 'aldeano', r'\baldeanos\b': 'aldeano',
    r'\bbreed(?:ing)?\b': 'reproducir', r'\breprodu[cz]\w*\b': 'reproducir',
    r'\bcriar\b': 'reproducir', r'\bdiamonds?\b': 'diamante',
    r'\bdiamantes\b': 'diamante', r'\bmending\b': 'reparacion',
    r'\bunbreaking\b': 'irrompibilidad', r'\belytras?\b': 'elitros',
    r'\bcoordenadas\b': 'coordenada', r'\bportales\b': 'portal',
    r'\bmobs?\b': 'criatura', r'\bcriaturas\b': 'criatura',
    r'\bspawne\w*\b': 'aparecer', r'\baparec\w*\b': 'aparecer',
    r'\bcreepers\b': 'creeper', r'\bencantamientos\b': 'encantamiento',
    r'\btortugas\b': 'tortuga', r'\bpeces\b': 'pez',
    r'\bendermen\b': 'enderman', r'\bgolems\b': 'golem',
}
VACIAS = set('a al algo algun alguna aunque con como cual cuando de del donde el ella en es esta este estos hay la las lo los me mi mis o para por porque puedo que se si sobre su sus te tengo tiene un una unos usar yo hacer hago consigo conseguir busco forma formas minecraft java edition quiero necesito encuentro encontrar'.split())
ENTIDADES = set('netherita cobre amatista material madera piedra palo hacha pala azada casco pechera pantalones botas bug fallo atajo truco teclado inventario chunk duplicacion cueva obsidiana experiencia fortaleza muerte inventario wither esqueleto aldeano diamante lapislazuli esmeralda hierro oro cuero pez tortuga enderman creeper zombi bruja evocador saqueador ghast blaze piglin strider shulker arana lobo caballo oveja pollo gato trigo patata zanahoria cactus cacao semilla roble saco portal nether elitros mapa coordenada armadura escudo espada pico libro encantamiento infinidad flecha tolva vagoneta horno observador piston redstone andamio champinon cristal dragon golem base castillo casa cama nieve hielo agua lava comida hambre'.split())


@lru_cache(maxsize=24000)
def corregir_termino(palabra):
    cercana = difflib.get_close_matches(palabra, sorted(ENTIDADES), n=1, cutoff=0.9)
    return cercana[0] if cercana else palabra


def normalizar(texto):
    texto = unicodedata.normalize('NFKD', texto.casefold())
    texto = ''.join(c for c in texto if not unicodedata.combining(c))
    texto = re.sub(r'\bdonde saco\b', 'donde consigo', texto)
    if re.search(r'\bofertas?\b', texto):
        texto = re.sub(r'\b(?:agot\w*|acabaron|acabado|acabadas)\b', 'reponer', texto)
        texto = re.sub(r'\breponen\b', 'reponer', texto)
    texto = re.sub(r'\bno (?:tienen|tiene|dan|tengan) (?:bebes|crias)\b', 'no reproducir', texto)
    for patron, sustituto in SINONIMOS.items():
        texto = re.sub(patron, sustituto, texto)
    palabras = []
    for palabra in re.findall(r'[a-z0-9]+', texto):
        if palabra.endswith('s') and palabra[:-1] in ENTIDADES:
            palabra = palabra[:-1]
        elif palabra.endswith('es') and palabra[:-2] in ENTIDADES:
            palabra = palabra[:-2]
        if palabra not in ENTIDADES and len(palabra) >= 6:
            palabra = corregir_termino(palabra)
        if palabra not in VACIAS:
            palabras.append(palabra)
    return ' '.join(palabras)


@dataclass
class Resultado:
    texto: str
    intencion: str = ''
    similitud: float = 0.0
    fuente: str = ''
    estado: str = ''
    opciones: tuple = ()
    id_respuesta: str = ''
    origen: str = ''
    nota: str = ''
    fuentes: tuple = ()
    tema_predicho: str = ''
    enlace_recomendado: str = ''
    atribuciones: tuple = ()


class Chatbot:
    def __init__(self, carpeta=BASE, usuario='local', ruta_memoria=None, modelo_local=None):
        self.carpeta = Path(carpeta)
        self.revision = REVISION_MOTOR
        self.modelo_local = modelo_local
        self.vocabulario = Vocabulario()
        self.recetario = Recetario()
        self.enciclopedia = Enciclopedia()
        with (self.carpeta / 'corpus_espanol_preparado.csv').open(encoding='utf-8-sig', newline='') as archivo:
            corpus = {r['id_respuesta']: r for r in csv.DictReader(archivo)}
        with (self.carpeta / 'respuestas.csv').open(encoding='utf-8-sig', newline='') as archivo:
            filas = list(csv.DictReader(archivo))
        utilizables = filter(lambda f: bool(f['respuesta_es'].strip()) and f['estado_revision'] != 'borrador_con_fuente', filas)
        self.filas = []
        for fila in utilizables:
            if fila['id_respuesta'] not in corpus:
                raise ValueError('Hay una respuesta sin consulta de origen.')
            self.filas.append({**fila, 'claves': corpus[fila['id_respuesta']]['palabras_clave_es'],
                               'origen': 'corpus_arqade'})
        self.basicos = json.loads((self.carpeta / 'conocimientos_basicos.json').read_text(encoding='utf-8'))
        complemento = self.carpeta / 'conocimientos_complementarios.json'
        if complemento.is_file():
            self.basicos += json.loads(complemento.read_text(encoding='utf-8'))
        ampliacion = self.carpeta / 'conocimientos_mundo.json'
        if ampliacion.is_file():
            self.basicos += json.loads(ampliacion.read_text(encoding='utf-8'))
        tecnico = self.carpeta / 'conocimientos_tecnicos.json'
        self.tecnicos = json.loads(tecnico.read_text(encoding='utf-8')) if tecnico.is_file() else []
        self.basicos += self.tecnicos
        self.basicos += json.loads((self.carpeta / 'conocimientos_recomendaciones.json').read_text(encoding='utf-8'))
        self.basicos += json.loads((self.carpeta / 'conocimientos_guiados.json').read_text(encoding='utf-8'))
        self.basicos += conocimientos()
        self.basicos += self.recetario.registros
        self.basicos += self.enciclopedia.registros
        for dato in self.basicos:
            self.filas.append({
                'id_respuesta': dato['id'], 'id_pregunta': dato['id'],
                'consulta_cubierta': dato['consulta'], 'claves': dato['claves'],
                'respuesta_es': dato['respuesta'], 'intencion': dato['intencion'],
                'tipo_respuesta': 'informativa', 'version_minecraft': dato['version'],
                'estado_revision': 'sintesis_basica_documentada', 'origen': 'ampliacion_documentada',
                'fuente_oficial_adicional': dato['fuentes'][0], 'fuentes': dato['fuentes'],
                'url_pregunta': dato['fuentes'][0], 'url_respuesta_fuente': '',
                'atribuciones': dato.get('atribuciones', []),
            })
        self.indices = {f['id_respuesta']: i for i, f in enumerate(self.filas)}
        documentos = list(map(lambda f: normalizar(f['consulta_cubierta'] + ' ' + f['claves']), self.filas))
        self.consultas_exactas = {normalizar(f['consulta_cubierta']): i for i, f in enumerate(self.filas)}
        self.palabras = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
        self.caracteres = TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5), sublinear_tf=True)
        self.matriz_palabras = self.palabras.fit_transform(documentos)
        self.matriz_caracteres = self.caracteres.fit_transform(documentos)
        self.entidades_documentos = [set(d.split()) & ENTIDADES for d in documentos]
        self.identificadores_documentos = [self.vocabulario.reconocer(f['consulta_cubierta'] + ' ' + f['claves']) for f in self.filas]
        self.acciones_documentos = [set(d.split()) & {'quitar', 'reproducir', 'entrar'} for d in documentos]
        # El árbol propone el tópico; las reglas y la similitud eligen la respuesta concreta.
        self.arbol = DecisionTreeClassifier(max_depth=12, min_samples_leaf=2, random_state=42)
        self.arbol.fit(self.matriz_palabras, [f['intencion'] for f in self.filas])
        self.memoria = Memoria(usuario, ruta_memoria)
        self.version = ''
        self.pregunta_pendiente = ''
        self.ultima_pregunta = ''
        self.ultimo_resultado = None
        self.ultima_respuesta = ''
        self.opciones = ()
        self.chat = self.memoria.crear_chat()

    def reiniciar(self):
        self.version = ''
        self.pregunta_pendiente = ''
        self.ultima_pregunta = ''
        self.ultimo_resultado = None
        self.ultima_respuesta = ''
        self.opciones = ()
        self.chat = self.memoria.crear_chat()

    def abrir_chat(self, identificador):
        if identificador not in {c['id'] for c in self.memoria.chats()}:
            raise ValueError('Conversación no disponible en este espacio.')
        self.chat = identificador
        turnos = self.memoria.turnos(identificador)
        self.ultima_pregunta = turnos[-1]['resultado'].get('consulta_contexto', turnos[-1]['pregunta']) if turnos else ''
        self.ultimo_resultado = None
        self.pregunta_pendiente = ''
        self.ultima_respuesta = ''
        self.version = turnos[-1]['resultado'].get('version_usuario', '') if turnos else ''
        if turnos:
            ultimo = turnos[-1]['resultado']
            self.ultimo_resultado = Resultado(**{f.name: ultimo[f.name] for f in fields(Resultado) if f.name in ultimo})
            self.ultima_respuesta = ultimo.get('id_respuesta', '')
            if ultimo.get('estado') not in {'fuera_de_tema', 'saludo', 'enseñanza'}:
                self.pregunta_pendiente = self.ultima_pregunta

    def marcar_util(self, util=True):
        if self.ultimo_resultado and self.ultimo_resultado.id_respuesta in self.indices:
            fila = self.filas[self.indices[self.ultimo_resultado.id_respuesta]]
            if util and fila['tipo_respuesta'] == 'informativa':
                self.memoria.reforzar(normalizar(self.ultima_pregunta), fila['id_respuesta'])
                return True
        return False

    def _entregar(self, indice, puntuacion, consulta, tema=''):
        fila = self.filas[indice]
        self.ultima_respuesta = fila['id_respuesta']
        texto = fila['respuesta_es']
        nota = ''
        version_fuente = fila['version_minecraft']
        if fila['tipo_respuesta'] == 'informativa':
            versiones = re.findall(r'\b1\.\d+(?:\.\d+)?\b', version_fuente)
            if fila['origen'] == 'corpus_arqade' and self.version and versiones and self.version not in versiones:
                return Resultado(
                    f'La publicación describe Java {versiones[0]}, pero tú usas {self.version}. '
                    'No tengo comprobada esa solución para tu versión. ¿Puedes describir qué sucede en tu mundo?',
                    fila['intencion'], float(puntuacion), fila['url_pregunta'],
                    'version_sin_verificar', id_respuesta=fila['id_respuesta'],
                    origen=fila['origen'], tema_predicho=tema)
            nota = version_fuente or 'Fuente histórica; la versión concreta no se especifica.'
        fuentes = tuple(fila.get('fuentes', ()))
        return Resultado(texto, fila['intencion'], float(puntuacion),
                         fila['fuente_oficial_adicional'] or fila['url_respuesta_fuente'] or fila['url_pregunta'],
                         fila['estado_revision'], id_respuesta=fila['id_respuesta'],
                         origen=fila['origen'], nota=nota, fuentes=fuentes, tema_predicho=tema)

    def _basico_aplicable(self, limpio, original):
        tokens = set(limpio.split())
        for dato in self.basicos:
            if any(re.search(patron, original) for patron in dato.get('patrones', [])):
                return dato['id']
        reglas = (
            (lambda: 'wither' in tokens and not tokens & {'esqueleto', 'storm'} and bool(re.search(r'\b(?:invocar|invoco|invoca|invocarlo|invocacion|summon|crear|creo|hacer|hago|aparecer)\b', original)), 'base-wither'),
            (lambda: 'diamante' in tokens and not tokens & {'espada', 'fortuna', 'probabilidad', 'arcilla', 'grava', 'maxima', 'encantamiento', 'portal', 'libro'}, 'base-diamantes'),
            (lambda: 'aldeano' in tokens and ('reproducir' in tokens or 'comida' in tokens), 'base-aldeanos'),
            (lambda: 'portal' in tokens and 'end' not in tokens and bool(re.search(r'\b(?:hago|hacer|construir|construyo|fabricar|creo|crear|materiales)\b', original)), 'base-portal'),
            (lambda: 'lapislazuli' in tokens and not tokens & {'cuanto', 'cantidad', 'fortuna', 'suelta', 'distribucion'}, 'base-lapislazuli'),
            (lambda: 'hierro' in tokens and not tokens & {'golem', 'granja', 'armadura', 'espada', 'escudo', 'reputacion'}, 'base-hierro'),
            (lambda: {'mesa', 'encantamiento'} <= tokens and bool(re.search(r'\b(?:fabricar|hacer|hago|craftear|consigo|conseguir|creo|crear)\b', original)) and not tokens & {'romper', 'recoger', 'pico', 'seda'}, 'base-mesa'),
            (lambda: bool(tokens & {'pan', 'comida', 'hambre'}) and not tokens & {'aldeano', 'pez', 'tortuga', 'patata', 'zanahoria'}, 'base-pan'),
            (lambda: 'coordenada' in tokens and not tokens & {'portal', 'semilla', 'mapa', 'cambio', 'cambiaron'}, 'base-coordenadas'),
        )
        identificador = next((id_dato for predicado, id_dato in reglas if predicado()), '')
        if identificador == 'base-aldeanos' and self.version:
            version = re.match(r'1\.(\d+)', self.version)
            if version and int(version.group(1)) < 14:
                return ''
        return identificador

    def _dato_personal(self, limpio):
        tokens = set(limpio.split()) - {'llama', 'llamo', 'esta', 'estoy', 'tiene', 'tienen', 'nombre', 'recuerda', 'recuerdame', 'coordenada', 'coordenadas'}
        candidatos = []
        for dato in self.memoria.conocimientos():
            palabras = set(dato['palabras'].split())
            coincidencias = tokens & palabras
            if coincidencias and (len(coincidencias) >= 2 or tokens <= palabras):
                candidatos.append((len(coincidencias) / max(len(tokens), 1), dato))
        if candidatos:
            puntuacion, dato = max(candidatos, key=lambda c: c[0])
            if puntuacion >= 0.5:
                return Resultado('Recuerdo este dato que me enseñaste:\n\n' + dato['texto'],
                                 similitud=puntuacion, estado='memoria_personal',
                                 id_respuesta=f'memoria-{dato["id"]}', origen='enseñado_por_usuario',
                                 nota='Dato enseñado por ti. No está verificado por las fuentes del corpus.')
        return None

    def responder(self, mensaje):
        self._consulta_actual = mensaje.strip()
        resultado = self._responder(mensaje.strip())
        if self.modelo_local and self._usar_modelo(mensaje, resultado):
            resultado = self._generar_local(mensaje, resultado)
        guardado = asdict(resultado)
        guardado['version_usuario'] = self.version
        guardado['consulta_contexto'] = self._consulta_actual
        self.memoria.guardar_turno(self.chat, mensaje, guardado)
        if resultado.estado not in {'saludo', 'feedback', 'enseñanza', 'version_anotada'}:
            self.ultima_pregunta = self._consulta_actual
            self.ultimo_resultado = resultado
            if resultado.estado != 'fuera_de_tema':
                self.pregunta_pendiente = self._consulta_actual
        return resultado

    def _usar_modelo(self, mensaje, resultado):
        if resultado.origen == 'limite_documental':
            return False
        if resultado.estado in {'saludo', 'feedback', 'enseñanza', 'version_anotada', 'referencia_mapa', 'aclaracion_receta', 'memoria_personal', 'aclaracion_version', 'bug_sin_verificar', 'version_sin_verificar', 'dato_enciclopedia', 'aclaracion'}:
            return False
        if resultado.id_respuesta.startswith(('receta-', 'catalogo-receta-', 'material-', 'bug-', 'recomendacion-', 'guia-')) or resultado.estado == 'limite_edicion':
            return False
        categoria = regla_ajena(mensaje)
        return not categoria or categoria == 'edicion' or bool(re.search(r'\bminecraft\b', texto_simple(mensaje)))

    def _apoyo_seguimiento(self, mensaje):
        if not es_seguimiento(mensaje):
            return None, False
        palabras = self.enciclopedia.palabras(mensaje) - {'quedo', 'puedo', 'queda', 'estar', 'estoy'}
        tema = self.vocabulario.reconocer(self.pregunta_pendiente)
        apoyos = []
        for i, fila in enumerate(self.filas):
            if tema & self.identificadores_documentos[i] and not fila['id_respuesta'].startswith(('ficha-', 'receta-', 'catalogo-receta-')):
                coincidencias = palabras & self.enciclopedia.palabras(fila['respuesta_es'][:1100])
                curado = fila['id_respuesta'].startswith(('mundo-', 'extra-', 'guia-', 'base-'))
                if coincidencias:
                    apoyos.append((len(coincidencias), curado, i))
        if not apoyos:
            return None, False
        coincidencias, curado, indice = max(apoyos)
        directo = curado and 0 < len(palabras) <= 3 and coincidencias == len(palabras)
        return indice, directo

    def _generar_local(self, mensaje, respaldo):
        vp = self.palabras.transform([normalizar(self._consulta_actual)])
        puntos = (self.matriz_palabras @ vp.T).toarray().ravel()
        puntos *= np.array([not f['id_respuesta'].startswith(('ficha-', 'biomas-cantidad-')) for f in self.filas])
        indices = [int(i) for i in np.argsort(puntos)[::-1][:4] if puntos[i] > 0.05]
        if respaldo.id_respuesta in self.indices:
            primero = self.indices[respaldo.id_respuesta]
            indices = [primero] + [i for i in indices if i != primero]
            indices = indices[:4]
        apoyo, _ = self._apoyo_seguimiento(mensaje)
        if apoyo is not None:
            indices = ([apoyo] + [i for i in indices if i != apoyo])[:4]
        referencias = [{'id': self.filas[i]['id_respuesta'],
                        'pregunta': self.filas[i]['consulta_cubierta'],
                        'respuesta': self.filas[i]['respuesta_es'][:1100],
                        'version': self.filas[i]['version_minecraft']} for i in indices]
        if not referencias:
            return respaldo
        try:
            respuesta = self.modelo_local.responder(mensaje, self.memoria.turnos(self.chat), referencias, self.version,
                                                   self.memoria.conocimientos())
        except (OSError, ValueError, KeyError, TypeError):
            respaldo.nota = (respaldo.nota + ' ' if respaldo.nota else '') + 'El modelo local no respondió. Se muestra el resultado del corpus.'
            return respaldo
        if not respuesta['minecraft']:
            if self.vocabulario.reconocer(self._consulta_actual):
                respaldo.nota = (respaldo.nota + ' ' if respaldo.nota else '') + 'Se conserva el corpus: el modelo clasificó incorrectamente un término del juego como ajeno.'
                return respaldo
            texto, enlace = respuesta_ajena(mensaje)
            return Resultado(texto, estado='fuera_de_tema', enlace_recomendado=enlace)
        ids_ofrecidos = {r['id'] for r in referencias}
        if not any(f in ids_ofrecidos for f in respuesta['fuentes']):
            return Resultado('Reconozco la consulta, pero no tengo información suficiente en mis referencias para responderla con seguridad. ¿Puedes precisar el objeto, la situación y la versión?',
                             estado='sin_conocimiento', nota='La respuesta generada se descartó porque no aportó referencias válidas.')
        fuentes = []
        atribuciones = []
        for identificador in respuesta['fuentes']:
            if identificador in ids_ofrecidos:
                fila = self.filas[self.indices[identificador]]
                fuentes.extend([fila.get('fuente_oficial_adicional', ''), fila.get('url_pregunta', ''), *fila.get('fuentes', [])])
                atribuciones.extend(fila.get('atribuciones', []))
                if fila.get('autor_respuesta_fuente'):
                    atribuciones.append({'autor': fila['autor_respuesta_fuente'],
                                         'url_autor': fila.get('url_autor_respuesta_fuente', ''),
                                         'url': fila.get('url_respuesta_fuente') or fila['url_pregunta'],
                                         'licencia': fila.get('licencia_respuesta_fuente', '')})
        fuentes = tuple(dict.fromkeys(f for f in fuentes if f))
        nota = 'Respuesta redactada en tu equipo con referencias del corpus.'
        return Resultado(respuesta['respuesta'].strip(), estado='respuesta_generada', origen='modelo_local',
                         fuentes=fuentes, nota=nota, atribuciones=tuple(atribuciones))

    def _responder(self, mensaje):
        mapa = enlace_chunkbase(mensaje)
        if mapa:
            return Resultado(
                f"Este enlace abre Seed Map con la semilla {mapa['semilla']}. "
                'Revisa la edición, la versión con la que se generó la zona y la dimensión en Chunkbase. '
                'Allí puedes buscar biomas y estructuras. Yo no he calculado ni comprobado sus coordenadas.',
                estado='referencia_mapa', fuente='https://www.chunkbase.com/apps/seed-map',
                enlace_recomendado=mapa['enlace'])
        if not mensaje:
            return Resultado('¿Qué quieres saber sobre Minecraft?', estado='aclaracion')
        partes = separar_preguntas(mensaje)
        if len(partes) > 1 and not extraer_ensenanza(mensaje):
            self.pregunta_pendiente = ''
            # Cada llamada recursiva recibe una sola pregunta y alcanza el caso base.
            resultados = list(map(self._responder, partes))
            fuentes = tuple(dict.fromkeys(f for r in resultados for f in (r.fuente, *r.fuentes) if f))
            return Resultado('\n\n'.join(r.texto for r in resultados), estado='respuesta_compuesta',
                             fuentes=fuentes, origen='composicion_de_respuestas_documentadas')
        simple = texto_simple(mensaje).strip(' .!¡¿?')
        if simple in {'hola', 'buenas', 'buenos dias', 'buenas tardes'}:
            return Resultado('Hola. Soy tu compañero de Minecraft. ¿Qué estás intentando hacer en tu mundo?', estado='saludo')
        if simple in {'adios', 'hasta luego', 'nos vemos', 'salir'}:
            return Resultado('Hasta luego. Que los creepers respeten tu próxima construcción.', estado='saludo')
        if simple in {'que puedes hacer', 'quien eres', 'como funcionas', 'ayuda'}:
            if self.modelo_local:
                return Resultado('Soy tu compañero de Minecraft. Puedo conversar sobre materiales, recetas, criaturas, construcciones, trucos y fallos, usando tu historial y el corpus local. Indica edición y versión cuando puedan cambiar la respuesta. Todo se procesa en tu equipo.', estado='saludo')
            return Resultado('Te ayudo con supervivencia, atajos, trucos y bugs documentados de Minecraft Java; recuerdo el contexto y los datos que me enseñas. '
                             'Puedes preguntarme por recursos, aldeanos, portales, equipo o exploración.', estado='saludo')
        if simple in {'que es minecraft', 'de que trata minecraft', 'explicame minecraft'}:
            return self._entregar(self.indices['base-introduccion'], 1.0, mensaje)
        if simple in {'no me sirvio', 'eso esta mal', 'no es correcto'}:
            self.memoria.retirar_expresion(normalizar(self.ultima_pregunta))
            self.ultimo_resultado = None
            return Resultado('Gracias por avisarme. Dejaré de usar esa asociación aprendida. '
                             '¿Qué parte no coincide con lo que ocurre en tu mundo?', estado='feedback')
        if es_afirmacion_util(mensaje):
            aprendio = self.marcar_util()
            return Resultado('¡Qué bien que te sirvió! Recordaré esa forma de preguntar.' if aprendio else
                             'De nada. Cuando quieras, seguimos explorando Minecraft.', estado='feedback')
        categoria = regla_ajena(mensaje)
        if categoria:
            self.pregunta_pendiente = ''
            texto, enlace = respuesta_ajena(mensaje, categoria)
            return Resultado(texto, estado='limite_edicion' if categoria == 'edicion' else 'fuera_de_tema', enlace_recomendado=enlace)
        enseñanza = extraer_ensenanza(mensaje)
        if enseñanza:
            palabras = normalizar(enseñanza)
            if not set(palabras.split()) & ENTIDADES and not self.vocabulario.reconocer(enseñanza):
                return Resultado('Puedo recordar datos de tu partida o de Minecraft. Incluye a qué objeto, criatura o lugar se refiere el dato.', estado='enseñanza')
            self.memoria.aprender(enseñanza, palabras)
            return Resultado('Lo recordaré como un dato que me enseñaste sobre Minecraft. Podré usarlo en próximas conversaciones de este espacio.',
                             estado='enseñanza', origen='enseñado_por_usuario')
        version = re.search(r'\b' + PATRON_VERSION + r'\b', simple)
        if version:
            self.version = version.group()
            declaracion = re.fullmatch(r'(?:ahora |ya |actualmente )?(?:(?:uso|juego|estoy en) )?(?:java |version )?' + PATRON_VERSION + r'[ .!]*', simple)
            if declaracion and not es_version(simple):
                return Resultado(f'Perfecto, tendré en cuenta Java {self.version}. ¿Qué quieres saber?', estado='version_anotada')
        consulta = mensaje
        if es_fragmento_material(mensaje):
            # Recupera también una aclaración corta guardada por una versión anterior del chat.
            anterior = self.pregunta_pendiente
            if not es_receta(anterior):
                for turno in reversed(self.memoria.turnos(self.chat)[-5:]):
                    pregunta = turno['pregunta']
                    if es_receta(pregunta):
                        anterior = pregunta
                        break
                    if not es_fragmento_material(pregunta) and not es_version(pregunta):
                        break
            if es_receta(anterior):
                consulta = anterior + ' ' + mensaje
        solo_version = es_version(mensaje) or bool(re.fullmatch(r'(?:java|version|uso java|estoy en)\s+' + PATRON_VERSION, simple))
        if self.pregunta_pendiente and (solo_version or es_seguimiento(mensaje)):
            if solo_version:
                consulta = self.pregunta_pendiente
            else:
                consulta = self.pregunta_pendiente + ' ' + mensaje
        elif solo_version:
            return Resultado(f'Perfecto, tendré en cuenta Java {self.version}. ¿Qué quieres saber?', estado='version_anotada')
        self._consulta_actual = consulta
        limpio = normalizar(consulta)
        if 'portal' in limpio and re.search(r'\b(?:equivocado|incorrecto|otro lugar)\b', texto_simple(consulta)):
            limpio += ' enlace destino'
        if not limpio:
            return Resultado('Cuéntame qué objeto o criatura te está dando problemas.', estado='aclaracion')
        consulta_tecnica = texto_simple(consulta).strip(' ¿?¡!.')
        if es_seguimiento(mensaje) and recomendacion(self.pregunta_pendiente) and re.search(r'\b(?:nether|end|cuevas?)\b', texto_simple(mensaje)):
            return Resultado('Para esa expedición necesito una guía específica de la dimensión o zona. No aplicaré el equipo básico del Overworld como si bastara para todos sus peligros. ¿Qué objetivo tienes y qué versión usas?', estado='aclaracion')
        consejo = recomendacion(mensaje)
        if not consejo and es_seguimiento(mensaje) and recomendacion(self.pregunta_pendiente):
            consejo = recomendacion('recomiendame ' + mensaje)
        consejo = consejo or recomendacion(consulta)
        if consejo:
            return self._entregar(self.indices[consejo], 1.0, consulta)
        for dato in self.tecnicos:
            if any(re.search(patron, consulta_tecnica) for patron in dato.get('patrones', [])):
                return self._entregar(self.indices[dato['id']], 1.0, consulta)
        if re.search(r'\b(?:bugs?|fallos?|errores?|glitches?|crash\w*|crashe\w*|lag|duplicar|duplicacion|duplico|dupear)\b', texto_simple(consulta)):
            if not self.version:
                return Resultado('Puedo ayudarte con bugs y duplicación de Minecraft Java, pero necesito la versión exacta y qué ocurre. '
                                 'Por ejemplo: «Java 26.3: los objetos aparecen desplazados». ¿Qué versión usas?',
                                 intencion='diagnosticar_bugs', estado='aclaracion_version')
            return Resultado(f'No tengo una solución comprobada para ese fallo en Java {self.version}. '
                             'Describe los pasos para reproducirlo y el resultado que esperabas. '
                             'No puedo confirmar un método de duplicación sin una fuente para esa versión.',
                             intencion='diagnosticar_bugs', estado='bug_sin_verificar',
                             enlace_recomendado='https://duckduckgo.com/?' + urlencode({'q': 'site:bugs.mojang.com Minecraft Java ' + self.version + ' ' + consulta}))
        receta = resolver_receta(consulta, self.version, self.vocabulario)
        if receta:
            if receta.get('id') in self.indices:
                return self._entregar(self.indices[receta['id']], 1.0, consulta)
            return Resultado(receta.get('aclaracion', 'No tengo una receta comprobada para esa combinación de objeto y material. ¿Puedes confirmar el nombre y la versión?'),
                             intencion='fabricar_construir', estado='aclaracion_receta')
        receta_catalogo = self.recetario.resolver(consulta, self.vocabulario)
        if receta_catalogo:
            return self._entregar(self.indices[receta_catalogo], 1.0, consulta)
        guia = guia_aplicable(mensaje)
        if guia:
            if guia == 'guia-altura-diamantes' and re.match(r'^1\.(?:[0-9]|1[0-7])(?:\.|$)', self.version):
                return Resultado('La distribución que tengo preparada es la de Java 1.18 en adelante. No voy a darte esas alturas como válidas para tu versión anterior.', estado='version_sin_verificar')
            resultado = self._entregar(self.indices[guia], 1.0, consulta)
            resultado.estado = 'dato_enciclopedia'
            return resultado
        contexto_propiedad = self.pregunta_pendiente if es_seguimiento(mensaje) and len(mensaje.split()) <= 6 else ''
        ficha = self.enciclopedia.resolver(mensaje, self.version, self.vocabulario, contexto_propiedad)
        if ficha and ficha in self.indices and not ficha.startswith('wiki-'):
            resultado = self._entregar(self.indices[ficha], 1.0, consulta)
            resultado.estado = 'dato_enciclopedia'
            if ficha.startswith('biomas-cantidad-') and self.version and self.version not in {'1.21.1', '1.21.11', '26.1'}:
                resultado.nota += f' Tu versión {self.version} no tiene un recuento propio en este catálogo; se muestra la referencia de Java 26.1.'
            return resultado
        apoyo, directo = self._apoyo_seguimiento(mensaje)
        if directo:
            resultado = self._entregar(apoyo, 1.0, consulta)
            resultado.estado = 'dato_enciclopedia'
            resultado.nota += ' Seguimiento resuelto directamente con una síntesis documentada del mismo tema.'
            return resultado
        if 'netherita' in normalizar(consulta).split() and not es_receta(consulta):
            if re.search(r'^(?:que es|para que sirve|como (?:consigo|obtengo|conseguir|obtener)|donde (?:consigo|obtengo)|explicame|netherita\b|netherite\b)', consulta_tecnica):
                return self._entregar(self.indices['material-netherita'], 1.0, consulta)
            return Resultado('Reconozco la netherita, pero no tengo una respuesta respaldada para esa propiedad o situación concreta. Puedo explicar cómo obtener el lingote o mejorar equipo; ¿qué necesitas comprobar?',
                             estado='sin_conocimiento')
        personal = self._dato_personal(limpio)
        if personal:
            return personal
        aprendido = self.memoria.expresion(limpio)
        if aprendido in self.indices:
            return self._entregar(self.indices[aprendido], 1.0, consulta)
        basico = self._basico_aplicable(limpio, texto_simple(consulta))
        fabricacion_estricta = bool(re.search(r'\b(?:crafte\w*|craft\w*|fabric\w*|recetas?)\b', texto_simple(consulta)))
        if fabricacion_estricta and basico not in {'base-mesa', 'base-portal'}:
            basico = ''
        if basico:
            return self._entregar(self.indices[basico], 1.0, consulta)
        if limpio in self.consultas_exactas:
            return self._entregar(self.consultas_exactas[limpio], 1.0, consulta)
        if ficha and ficha.startswith('wiki-'):
            resultado = self._entregar(self.indices[ficha], 1.0, consulta)
            resultado.estado = 'dato_enciclopedia'
            return resultado
        if re.search(r'\b(?:pesa|pesan|peso|kilogramos|kilometros por hora)\b', texto_simple(consulta)):
            return Resultado('No tengo un dato documentado para esa medida en Minecraft. ¿Te refieres a una mecánica concreta del juego?', estado='sin_conocimiento')
        entidades = set(limpio.split()) & ENTIDADES
        mena = re.search(r'\b(?:mineral|mena) de (.+?)(?: en |[?.!]|$)', texto_simple(mensaje))
        if mena and not any(not i.startswith('wiki:') for i in self.vocabulario.reconocer(mena[1])):
            return Resultado('No tengo documentada una mena con ese nombre en mi catálogo de Java sin mods. ¿Puedes confirmar el nombre y la versión?', estado='sin_conocimiento', origen='limite_documental')
        if fabricacion_estricta:
            return Resultado('No tengo una receta comprobada para ese objeto. Reconocer su nombre no basta para confirmar cómo se fabrica. ¿Puedes indicar el nombre exacto y tu versión de Java?',
                             intencion='fabricar_construir', estado='sin_conocimiento', origen='limite_documental',
                             enlace_recomendado='https://minecraft.wiki/?' + urlencode({'search': consulta}))
        entidades_documentos = self.entidades_documentos
        if not entidades:
            reconocido = self.vocabulario.reconocer(consulta)
            if reconocido and any(reconocido & ids for ids in self.identificadores_documentos):
                entidades = reconocido
                entidades_documentos = self.identificadores_documentos
        if not entidades:
            reconocido = self.vocabulario.reconocer(consulta)
            return Resultado('Reconozco ese término de Minecraft, pero todavía no tengo una respuesta respaldada para esa pregunta. ¿Qué quieres hacer con él?' if reconocido else
                             'No encuentro una respuesta respaldada. ¿Te refieres a un objeto, criatura o mecánica de Minecraft? Dame su nombre o un poco más de contexto.',
                             estado='sin_conocimiento', enlace_recomendado='https://minecraft.wiki/?' + urlencode({'search': mensaje}))
        if len(limpio.split()) == 1:
            return Resultado('¿Qué quieres hacer con ese objeto o criatura? Cuéntame tu duda y te respondo aquí mismo.', estado='aclaracion')
        vp = self.palabras.transform([limpio])
        vc = self.caracteres.transform([limpio])
        puntuaciones = (0.8 * (self.matriz_palabras @ vp.T).toarray().ravel()
                        + 0.2 * (self.matriz_caracteres @ vc.T).toarray().ravel())
        # Una medida técnica no responde una pregunta general sobre comportamiento.
        puntuaciones *= np.array([not f['id_respuesta'].startswith(('ficha-', 'biomas-cantidad-')) for f in self.filas])
        if re.match(r'^[¿? ]*(?:que es|que son|para que sirve|como funciona|que hace)\b', texto_simple(mensaje)):
            puntuaciones *= np.array([not f['id_respuesta'].startswith(('receta-', 'catalogo-receta-')) for f in self.filas])
        acciones = set(limpio.split()) & {'quitar', 'reproducir', 'entrar'}
        if acciones:
            compatibles = np.array([acciones <= a for a in self.acciones_documentos])
            if compatibles.any():
                puntuaciones *= compatibles
        cobertura = np.array([len(entidades & e) / len(entidades) for e in entidades_documentos])
        mejor_cobertura = max(cobertura[puntuaciones > 0], default=0)
        if len(entidades) > 1 and mejor_cobertura <= 0.5 and not acciones:
            puntuaciones[:] = 0
        if mejor_cobertura:
            puntuaciones *= (cobertura == mejor_cobertura)
        else:
            puntuaciones[:] = 0
        # Predicción aprendida usada solo para desempatar candidatos ya relacionados.
        tema = str(self.arbol.predict(vp)[0])
        puntuaciones += np.array([0.015 if f['intencion'] == tema and p > 0 else 0
                                 for f, p in zip(self.filas, puntuaciones)])
        mejor = int(np.argmax(puntuaciones))
        puntos = float(puntuaciones[mejor])
        if puntos < 0.24:
            fragmento = self.enciclopedia.buscar_fragmento(consulta)
            if fragmento:
                resultado = self._entregar(self.indices[fragmento], 1.0, consulta)
                resultado.estado = 'dato_enciclopedia'
                return resultado
            return Resultado('Todavía no tengo una respuesta respaldada para esa duda de Minecraft. ¿Puedes describir qué intentas hacer o qué ocurre?',
                             estado='sin_conocimiento', enlace_recomendado='https://minecraft.wiki/?' + urlencode({'search': mensaje}),
                             tema_predicho=tema)
        fila = self.filas[mejor]
        if fila['tipo_respuesta'] == 'aclaracion' and self.ultimo_resultado and fila['id_respuesta'] == self.ultimo_resultado.id_respuesta:
            return Resultado('Con los datos que me diste aún no puedo confirmar una solución. '
                             'Conservo el contexto, pero necesitaría ampliar o comprobar esa información antes de responder con seguridad.',
                             fila['intencion'], puntos, fila['url_pregunta'], 'sin_conocimiento',
                             tema_predicho=tema)
        return self._entregar(mejor, puntos, consulta, tema)

def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pregunta', help='Consulta única, sin iniciar conversación interactiva.')
    parser.add_argument('--version', default='', help='Versión de Minecraft del usuario.')
    parser.add_argument('--detalle', action='store_true', help='Muestra intención y similitud de recuperación.')
    parser.add_argument('--espacio', help='Identificador de memoria de la dirección del navegador.')
    args = parser.parse_args()
    try:
        if args.espacio and not re.fullmatch(r'[a-f0-9]{32}', args.espacio):
            parser.error('El identificador de espacio debe tener 32 caracteres hexadecimales.')
        usuario = hashlib.sha256(args.espacio.encode()).hexdigest() if args.espacio else 'local'
        bot = Chatbot(usuario=usuario)
    except (OSError, ValueError) as error:
        parser.exit(1, f'No se pudo cargar el corpus: {error}\n')
    bot.version = args.version
    if not args.pregunta:
        print('Compañero Minecraft | Supervivencia en Java Edition')
        print('Escribe tu pregunta. Comandos: salir, reiniciar, ayuda. Ctrl+C también termina la sesión.')
    while True:
        try:
            mensaje = args.pregunta if args.pregunta is not None else input('\nTú: ')
        except (EOFError, KeyboardInterrupt):
            print('\nHasta luego.')
            break
        comando = mensaje.strip().casefold()
        if comando in ('salir', 'adios', 'adiós'):
            print('Hasta luego.')
            break
        if comando == 'reiniciar':
            bot.reiniciar()
            print('Conversación reiniciada.')
        elif comando == 'ayuda':
            print('Pregunta, por ejemplo: ¿Cómo consigo lapislázuli? Puedes incluir tu versión o enseñarme algo escribiendo: aprende que mi base está en X=100, Y=64, Z=200.')
        else:
            resultado = bot.responder(mensaje)
            print('\nBot: ' + resultado.texto)
            if resultado.nota:
                print('Contexto: ' + resultado.nota)
            if resultado.enlace_recomendado:
                print('Puedes buscar aquí: ' + resultado.enlace_recomendado)
            if resultado.fuente:
                print('Fuente: ' + resultado.fuente)
            if args.detalle and resultado.intencion:
                print(f'Intención: {resultado.intencion} | Similitud: {resultado.similitud:.3f}')
        if args.pregunta is not None:
            break


if __name__ == '__main__':
    main()
