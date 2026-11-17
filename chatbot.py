"""Chatbot de consultas de Minecraft Java Edition para la terminal."""
import argparse
import csv
import difflib
import re
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

BASE = Path(__file__).resolve().parent
SINONIMOS = {
    r'\blapis\s+lazuli\b': 'lapislazuli',
    r'\belitras?\b': 'elitros', r'\balas\b': 'elitros',
    r'\b(?:volar|vuelo|volando|bolar)\b': 'volar',
    r'\b(?:enchant|enchants)\b': 'encantamiento',
    r'\binfinito\b': 'infinidad',
    r'\b(?:quitar|quito|quitarle|eliminar|eliminarle)\b': 'quitar',
    r'\b(?:asusta|asustan|miedo|temen)\b': 'miedo',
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
ENTIDADES = set('aldeano diamante lapislazuli esmeralda hierro oro cuero pez tortuga enderman creeper zombi bruja evocador saqueador ghast blaze piglin strider shulker arana lobo caballo oveja pollo gato trigo patata zanahoria cactus cacao semilla roble saco portal nether elitros mapa coordenada armadura escudo espada pico libro encantamiento infinidad flecha tolva vagoneta horno observador piston redstone andamio champinon cristal dragon golem cama nieve hielo agua lava comida hambre'.split())


def normalizar(texto):
    texto = unicodedata.normalize('NFKD', texto.casefold())
    texto = ''.join(c for c in texto if not unicodedata.combining(c))
    texto = re.sub(r'\bdonde saco\b', 'donde consigo', texto)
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
            cercana = difflib.get_close_matches(palabra, sorted(ENTIDADES), n=1, cutoff=0.9)
            if cercana:
                palabra = cercana[0]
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


class Chatbot:
    def __init__(self, carpeta=BASE):
        carpeta = Path(carpeta)
        with (carpeta / 'corpus_espanol_preparado.csv').open(encoding='utf-8-sig', newline='') as archivo:
            corpus = {r['id_respuesta']: r for r in csv.DictReader(archivo)}
        with (carpeta / 'respuestas.csv').open(encoding='utf-8-sig', newline='') as archivo:
            respuestas = list(csv.DictReader(archivo))
        self.filas = []
        documentos = []
        self.consultas_exactas = {}
        for fila in respuestas:
            if fila['estado_revision'] == 'borrador_con_fuente' or not fila['respuesta_es'].strip():
                continue
            origen = corpus.get(fila['id_respuesta'])
            if origen is None:
                raise ValueError('Hay una respuesta sin consulta de origen.')
            self.filas.append(fila)
            self.consultas_exactas.setdefault(normalizar(fila['consulta_cubierta']), len(self.filas) - 1)
            documentos.append(normalizar(fila['consulta_cubierta'] + ' ' + origen['palabras_clave_es']))
        if not documentos:
            raise ValueError('El corpus no tiene respuestas disponibles.')
        # Las palabras reconocen el tema; los caracteres toleran pequeños errores al escribir.
        self.palabras = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
        self.caracteres = TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5), sublinear_tf=True)
        self.matriz_palabras = self.palabras.fit_transform(documentos)
        self.matriz_caracteres = self.caracteres.fit_transform(documentos)
        self.entidades_documentos = [set(d.split()) & ENTIDADES for d in documentos]
        self.acciones_documentos = [set(d.split()) & {'quitar', 'reproducir'} for d in documentos]
        self.version = ''
        self.pregunta_pendiente = ''
        self.ultima_respuesta = ''
        self.opciones = ()

    def reiniciar(self):
        self.version = ''
        self.pregunta_pendiente = ''
        self.ultima_respuesta = ''
        self.opciones = ()

    def _entregar(self, indice, puntuacion, consulta):
        fila = self.filas[indice]
        self.opciones = ()
        self.pregunta_pendiente = consulta if fila['tipo_respuesta'] == 'aclaracion' else ''
        self.ultima_respuesta = fila['id_respuesta']
        texto = fila['respuesta_es']
        if fila['tipo_respuesta'] == 'informativa':
            version_fuente = fila['version_minecraft']
            versiones = re.findall(r'\b1\.\d+(?:\.\d+)?\b', version_fuente)
            if self.version and versiones and self.version not in versiones:
                self.pregunta_pendiente = ''
                texto = (f'La fuente de esta consulta indica {version_fuente} y has indicado Java {self.version}. '
                         'El corpus todavía no verifica esa respuesta para tu versión. Consulta la fuente antes de aplicar sus instrucciones.')
                return Resultado(texto, fila['intencion'], float(puntuacion), fila['url_pregunta'],
                                 'version_sin_verificar', id_respuesta=fila['id_respuesta'])
            if version_fuente:
                texto += f'\nVersión indicada en la fuente: {version_fuente}.'
            if fila['verificacion_vigencia'] == 'pendiente_para_version_objetivo':
                texto += '\nLa compatibilidad de esta respuesta con tu versión aún requiere comprobación.'
        return Resultado(texto, fila['intencion'], float(puntuacion),
                         fila['fuente_oficial_adicional'] or fila['url_respuesta_fuente'] or fila['url_pregunta'],
                         fila['estado_revision'], id_respuesta=fila['id_respuesta'])

    def responder(self, mensaje):
        mensaje = mensaje.strip()
        if not mensaje:
            return Resultado('Escribe una pregunta sobre supervivencia en Minecraft Java.')
        if mensaje.isdigit() and self.opciones:
            seleccion = int(mensaje) - 1
            if 0 <= seleccion < len(self.opciones):
                indice, puntuacion = self.opciones[seleccion]
                return self._entregar(indice, puntuacion, self.filas[indice]['consulta_cubierta'])
            return Resultado(f'Elige un número entre 1 y {len(self.opciones)}.')
        if normalizar(mensaje) in ('hola', 'buenas', 'buenos dias', 'buenas tardes'):
            return Resultado('Hola. Puedo ayudarte con dudas de supervivencia en Minecraft Java. ¿Qué quieres saber?')
        texto_plano = unicodedata.normalize('NFKD', mensaje.casefold())
        texto_plano = ''.join(c for c in texto_plano if not unicodedata.combining(c))
        if (re.search(r'\b(?:bedrock|anillo|joyeria)\b', texto_plano)
                or re.search(r'\b(?:quiero|necesito|instalar|descargar)\s+(?:un\s+)?mods?\b', texto_plano)
                or re.search(r'\bportal\b.*\bcielo\b', texto_plano)):
            self.pregunta_pendiente = ''
            self.opciones = ()
            return Resultado('El corpus cubre supervivencia en Minecraft Java sin modificaciones. Puedo ayudarte con una consulta de ese ámbito.', estado='fuera_de_alcance')
        version = re.search(r'\b(?:1\.\d+(?:\.\d+)?|\d{2}w\d{2}[a-z])\b', mensaje.lower())
        if version:
            self.version = version.group()
        consulta = mensaje
        es_detalle = bool(re.match(r'^(?:tengo|son|hay|le |les |en |uso|java|normal|dificil)', mensaje.casefold()))
        seguimiento = bool(self.pregunta_pendiente and (
            (version and len(normalizar(mensaje).split()) <= 4)
            or (es_detalle and len(normalizar(mensaje).split()) <= 6)
        ))
        if seguimiento:
            consulta = self.pregunta_pendiente + ' ' + mensaje
        elif version and not re.sub(r'\b(?:java|version|minecraft)\b', '', mensaje[:version.start()].casefold()).strip():
            if not mensaje[version.end():].strip():
                return Resultado(f'Versión anotada: Java {self.version}. ¿Qué quieres consultar?')
        if not seguimiento:
            self.pregunta_pendiente = ''
        limpio = normalizar(consulta)
        if not limpio:
            return Resultado('Añade el objeto o la criatura y explica qué intentas hacer.')
        if ('mesa' in limpio and 'encantamiento' in limpio
                and re.search(r'\b(?:consigo|conseguir|fabricar|craftear|hacer)\b', texto_plano)
                and not re.search(r'\b(?:romper|pico|minar|seda|recoger)\b', limpio)):
            self.opciones = ()
            return Resultado('¿Quieres fabricar una mesa de encantamientos o recoger una que ya está colocada? El corpus tiene una respuesta sobre recogerla con un pico.', estado='aclaracion_accion')
        if 'portal' in limpio and re.search(r'\b(?:equivocado|incorrecto|otro lugar)\b', texto_plano):
            limpio += ' enlace destino'
        if limpio in self.consultas_exactas and not self.pregunta_pendiente:
            return self._entregar(self.consultas_exactas[limpio], 1.0, consulta)
        entidades = set(limpio.split()) & ENTIDADES
        tiene_accion = re.search(r'\b(?:como|cómo|donde|dónde|consigo|conseguir|encuentro|encontrar|buscar|obtengo|obtener)\b', mensaje.casefold())
        if len(limpio.split()) == 1 and entidades and not tiene_accion:
            self.opciones = ()
            self.pregunta_pendiente = ''
            return Resultado('¿Qué quieres saber sobre ese tema? Describe una acción o un problema concreto para buscar una respuesta pertinente.')
        vp = self.palabras.transform([limpio])
        vc = self.caracteres.transform([limpio])
        puntuaciones = (0.8 * (self.matriz_palabras @ vp.T).toarray().ravel()
                        + 0.2 * (self.matriz_caracteres @ vc.T).toarray().ravel())
        acciones = set(limpio.split()) & {'quitar', 'reproducir'}
        if acciones:
            compatibles = np.array([acciones <= a for a in self.acciones_documentos])
            if compatibles.any():
                puntuaciones *= compatibles
        if entidades:
            cobertura = np.array([len(entidades & e) / len(entidades) for e in self.entidades_documentos])
            mejor_cobertura = max(cobertura[puntuaciones > 0], default=0)
            if len(entidades) > 1 and mejor_cobertura <= 0.5 and not acciones:
                puntuaciones[:] = 0
            if mejor_cobertura:
                cobertura = (cobertura == mejor_cobertura).astype(float)
            puntuaciones *= cobertura
        else:
            puntuaciones[:] = 0
        orden = np.argsort(-puntuaciones)
        mejor = int(orden[0])
        puntos = float(puntuaciones[mejor])
        if puntos < 0.22:
            self.pregunta_pendiente = ''
            self.opciones = ()
            return Resultado('No encuentro una consulta suficientemente parecida. Puedo tratar minería, aldeanos, comida, exploración, equipo, combate y Nether. Describe qué quieres hacer y con qué objeto o criatura.')
        fila = self.filas[mejor]
        if self.pregunta_pendiente and fila['id_respuesta'] == self.ultima_respuesta:
            self.pregunta_pendiente = ''
            detalle = f' para Java {self.version}' if self.version else ''
            return Resultado(f'Gracias por el contexto. El corpus todavía no contiene una solución verificada{detalle} para esa situación. Puedes consultar la publicación de origen o formular otra duda.',
                             fila['intencion'], puntos, fila['url_pregunta'], 'sin_solucion_de_seguimiento')
        # Ante coincidencias cercanas se elige la consulta concreta, no solo su intención.
        segundo = float(puntuaciones[orden[1]])
        if puntos < 0.50 or (puntos - segundo < 0.055 and puntos < 0.85):
            self.opciones = tuple((int(i), float(puntuaciones[i])) for i in orden[:3] if puntuaciones[i] >= 0.18)
            self.pregunta_pendiente = ''
            opciones = tuple(self.filas[i]['consulta_cubierta'] for i, _ in self.opciones)
            return Resultado('Encontré estas consultas relacionadas. Elige el número que mejor describa tu duda o reformúlala.',
                             similitud=puntos, opciones=opciones)
        return self._entregar(mejor, puntos, consulta)


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pregunta', help='Consulta única, sin iniciar conversación interactiva.')
    parser.add_argument('--version', default='', help='Versión de Minecraft del usuario.')
    parser.add_argument('--detalle', action='store_true', help='Muestra intención y similitud de recuperación.')
    args = parser.parse_args()
    try:
        bot = Chatbot()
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
            print('Pregunta, por ejemplo: ¿Cómo consigo lapislázuli? Puedes incluir tu versión. Si aparecen opciones, escribe su número.')
        else:
            resultado = bot.responder(mensaje)
            print('\nBot: ' + resultado.texto)
            for numero, opcion in enumerate(resultado.opciones, 1):
                print(f'{numero}. {opcion}')
            if resultado.fuente:
                print('Fuente: ' + resultado.fuente)
            if args.detalle and resultado.intencion:
                print(f'Intención: {resultado.intencion} | Similitud: {resultado.similitud:.3f}')
        if args.pregunta is not None:
            break


if __name__ == '__main__':
    main()
