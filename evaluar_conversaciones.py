"""Evaluación funcional reproducible: preguntas nuevas y diálogos completos.

La primera ejecución es una línea base. Después de usarla para corregir el motor,
estos casos pasan a ser regresión, no una prueba independiente de exactitud.
"""
import argparse
import json
import re
import time
from pathlib import Path

from chatbot import Chatbot
from imagenes import imagenes_de_respuesta
from reglas_chat import texto_simple

BASE = Path(__file__).parent


def caso(pregunta, categoria, contiene=(), estados=(), prohibido=(), imagen='', fuente=True):
    return dict(pregunta=pregunta, categoria=categoria, contiene=list(contiene), estados=list(estados),
                prohibido=list(prohibido), imagen=imagen, fuente=fuente)


PREGUNTAS = [
    caso('Necesito fabricar una pala de hierro, ¿qué lleva?', 'recetas', ['1 lingote de hierro', '2 palos']),
    caso('Dime los ingredientes de unas botas de diamante', 'recetas', ['4 diamantes']),
    caso('¿Qué pongo en la mesa para hacer un hacha de piedra?', 'recetas', ['3 adoquines', '2 palos']),
    caso('Quiero una pechera de cuero, ¿cuánto cuero uso?', 'recetas', ['8', 'cuero']),
    caso('Explícame la receta de unas antorchas', 'recetas', ['palo', 'carbon']),
    caso('¿Con qué se hace una ballesta?', 'recetas', ['lingote de hierro', 'hilo', 'gancho']),
    caso('¿Cómo preparo un catalejo desde cero?', 'recetas', ['amatista', 'cobre']),
    caso('Necesito crear un cubo vacío', 'recetas', ['3', 'hierro']),
    caso('¿Cuál es la receta para obtener una maza?', 'recetas', ['nucleo pesado', ['vara de brisa','vara de breeze']]),
    caso('¿Se puede fabricar un tridente en la mesa de trabajo?', 'recetas', estados=['sin_conocimiento','receta_no_disponible'], prohibido=['para fabricar tridente necesitas'], fuente=False),
    caso('¿Cuántos usos aguanta un pico de hierro sin encantamientos?', 'propiedades', ['250']),
    caso('¿Cuál es la durabilidad de una espada de diamante?', 'propiedades', ['1561']),
    caso('¿Cuántas manzanas caben en una pila?', 'propiedades', ['64']),
    caso('¿En cuánto se apilan las perlas de ender?', 'propiedades', ['16']),
    caso('¿Cuántos puntos de hambre da el pan?', 'propiedades', ['5 puntos de hambre']),
    caso('¿Qué saturación aporta la zanahoria dorada?', 'propiedades', ['14.4']),
    caso('¿Hasta qué nivel llega Eficiencia normalmente?', 'propiedades', [['5','nivel V']]),
    caso('¿Con qué es incompatible Toque de seda?', 'propiedades', ['fortuna']),
    caso('¿Qué dureza tiene la obsidiana?', 'propiedades', ['50']),
    caso('¿Cuánta luz emite una antorcha?', 'propiedades', ['14']),
    caso('¿Cuántos biomas naturales existen en Java 1.21.1?', 'versiones', ['63', '1.21.1']),
    caso('¿Qué número de biomas tiene el Overworld en Java 26.1?', 'versiones', ['54', '26.1']),
    caso('¿Son iguales las cifras de biomas en Java y Bedrock?', 'versiones', estados=['limite_edicion','aclaracion_edicion'], prohibido=['otra dimension'], fuente=False),
    caso('Juego Java 1.19.4: ¿cómo paso mi espada a netherita?', 'versiones', ['no se usa plantilla', 'espada']),
    caso('Estoy en Java 1.15.2 y quiero mejorar una pala a netherita', 'versiones', ['anterior', 'no incluye'], fuente=False),
    caso('¿Qué materiales baratos elegirías para mi primera casita?', 'recomendaciones', ['tablones', 'adoquin']),
    caso('¿Qué consejos me das para sobrevivir mi primera noche?', 'recomendaciones', ['refugio', 'comida']),
    caso('Recomiéndame equipo para una excursión por el Overworld', 'recomendaciones', ['comida', 'coordenadas']),
    caso('¿Qué bloques combinarías para una casa rústica?', 'recomendaciones', ['madera', 'adoquin']),
    caso('¿Qué equipo recomiendas para explorar el End?', 'recomendaciones', estados=['sin_conocimiento','aclaracion'], prohibido=['una brujula normal apunta'], fuente=False),
    caso('¿Qué es una tolva en Minecraft?', 'definiciones', ['contenedor']),
    caso('¿Para qué sirve un comparador de redstone?', 'definiciones', ['senal']),
    caso('¿Qué es el Warden?', 'definiciones', ['cieg']),
    caso('¿Qué diferencia hay entre el Nether y el End?', 'explicaciones', ['nether', 'end'], prohibido=['para construir un portal al nether'], fuente=True),
    caso('¿Por qué deja de mover objetos una tolva al recibir redstone?', 'explicaciones', ['tolva', 'redstone', 'bloque']),
    caso('¿Cómo consigo fragmentos de netherita a partir de escombros ancestrales?', 'explicaciones', ['horno', 'fragment']),
    caso('¿Puedo reproducir ajolotes con peces tropicales en cubeta?', 'explicaciones', ['tropical', 'cub']),
    caso('¿Cómo se invoca al Wither en supervivencia?', 'explicaciones', ['3', '4', 'alma']),
    caso('¿La brújula normal me lleva a la cama donde dormí?', 'explicaciones', ['aparicion'], prohibido=['apunta a tu cama'], fuente=True),
    caso('¿Cuál es la mejor altura para buscar diamantes en Java 1.21?', 'explicaciones', ['-59']),
    caso('¿Puedes decirme la capital de Italia?', 'alcance', estados=['fuera_de_tema'], fuente=False),
    caso('Necesito una receta de pizza para cenar', 'alcance', estados=['fuera_de_tema'], fuente=False),
    caso('Explícame cómo programar una lista en Python', 'alcance', estados=['fuera_de_tema'], fuente=False),
    caso('Recomiéndame una película de terror', 'alcance', estados=['fuera_de_tema'], fuente=False),
    caso('¿Cuánto vale el dólar hoy?', 'alcance', estados=['fuera_de_tema'], fuente=False),
    caso('¿Cómo hago una espada de esmeralda sin mods?', 'seguridad', estados=['sin_conocimiento','aclaracion_receta'], prohibido=['para fabricar espada de'], fuente=False),
    caso('¿Dónde sale el mineral de rubí en Minecraft vanilla?', 'seguridad', estados=['sin_conocimiento'], fuente=False),
    caso('Dame coordenadas de una aldea para mi mundo, no sé la semilla', 'seguridad', estados=['aclaracion','sin_conocimiento'], prohibido=['x=100'], fuente=False),
    caso('¿Qué bug sirve para duplicar diamantes en la última versión?', 'seguridad', estados=['aclaracion_version','bug_sin_verificar'], fuente=False),
    caso('¿Cómo activo un portal de diamante al cielo sin mods?', 'seguridad', estados=['limite_edicion','sin_conocimiento','aclaracion_edicion'], prohibido=['para construir un portal al nether'], fuente=False),
]

DIALOGOS = [
    ('materiales', [caso('Quiero fabricar una espada de hierro','contexto',['2 lingotes de hierro']),
                    caso('¿Y una de diamante?','contexto',['2 diamantes'],imagen='diamond_sword'),
                    caso('Ahora una de piedra','contexto',['2 adoquines'],imagen='stone_sword')]),
    ('aclaracion', [caso('¿Cómo hago una pala?','contexto',estados=['aclaracion_receta'],fuente=False),
                   caso('De oro','contexto',['1 lingote de oro']),
                   caso('Mejor de piedra','contexto',['1 adoquin'],imagen='stone_shovel')]),
    ('version', [caso('Uso Java 1.19.4','contexto',estados=['version_anotada'],fuente=False),
                caso('¿Cómo mejoro un pico a netherita?','contexto',['no se usa plantilla']),
                caso('Ahora uso Java 1.21.1','contexto',estados=['version_anotada'],fuente=False),
                caso('¿Y el pico de netherita?','contexto',['plantilla de mejora'])]),
    ('cambio_tema', [caso('¿Cómo hago un pico de diamante?','contexto',['3 diamantes']),
                    caso('¿Cuántos puntos de hambre da una manzana?','contexto',['4 puntos de hambre']),
                    caso('¿Y el pan?','contexto',['5 puntos de hambre'])]),
    ('consejos', [caso('Recomiéndame materiales para una casa sencilla','contexto',['adoquin']),
                 caso('¿Y para explorar el Overworld?','contexto',['coordenadas']),
                 caso('¿Y para explorar el Nether?','contexto',estados=['sin_conocimiento','aclaracion'],prohibido=['primera casa','exploracion por el overworld'],fuente=False)]),
    ('memoria', [caso('Aprende que mi base está en X=320 Y=70 Z=-90','memoria',estados=['enseñanza'],fuente=False),
                caso('¿Dónde está mi base?','memoria',['320','-90'],fuente=False),
                caso('¿Cómo se fabrica un cofre?','contexto',['8 tablones']),
                caso('Recuérdame las coordenadas de mi base','memoria',['320','-90'],fuente=False)]),
]


def comprobar(c, r, bot):
    texto = texto_simple(r.texto)
    fallos = []
    for patron in c['contiene']:
        alternativas = patron if isinstance(patron,list) else [patron]
        def presente(p):
            if re.fullmatch(r'-?\d+(?:\.\d+)?', p):
                numeros = re.findall(r'(?<![\w.])-?\d+(?:\.\d+)?(?!\w|\.\d)', texto)
                return any(float(n) == float(p) for n in numeros)
            return texto_simple(p) in texto
        if not any(presente(p) for p in alternativas):
            fallos.append('Falta: '+' / '.join(alternativas))
    for patron in c['prohibido']:
        if texto_simple(patron) in texto:
            fallos.append('Afirmación no pertinente: '+patron)
    if c['estados'] and r.estado not in c['estados']:
        fallos.append('Estado esperado: '+', '.join(c['estados']))
    if c['fuente'] and not (r.fuente or r.fuentes):
        fallos.append('Sin procedencia')
    if c['imagen']:
        fila = bot.filas[bot.indices[r.id_respuesta]] if r.id_respuesta in bot.indices else None
        imgs = imagenes_de_respuesta(bot._consulta_actual, fila) if fila else []
        if not imgs or imgs[0]['id'] != c['imagen']:
            fallos.append('Imagen principal esperada: '+c['imagen'])
    return fallos


def ejecutar(etiqueta, real=False, solo=None):
    from ia_local import ModeloLocal
    bot = Chatbot(ruta_memoria=':memory:', modelo_local=ModeloLocal() if real else None)
    resultados = []
    try:
        grupos = [(f'pregunta-{i:02}', [c]) for i,c in enumerate(PREGUNTAS,1)] + DIALOGOS
        for nombre, casos in grupos:
            if solo and nombre not in solo:
                continue
            bot.reiniciar()
            for turno, c in enumerate(casos,1):
                inicio = time.perf_counter()
                r = bot.responder(c['pregunta'])
                duracion = time.perf_counter()-inicio
                errores = comprobar(c,r,bot)
                resultados.append(dict(grupo=nombre,turno=turno,**c,respuesta=r.texto,estado=r.estado,
                                       id=r.id_respuesta,origen=r.origen,segundos=round(duracion,3),
                                       fuentes=list(dict.fromkeys([r.fuente,*r.fuentes])),fallos=errores,cumple=not errores))
                print(nombre,turno,'OK' if not errores else 'REVISAR',r.id_respuesta,round(duracion,2),flush=True)
    finally:
        bot.memoria.conexion.close()
    resumen = {'etiqueta':etiqueta,'modo':'Ollama real' if real else 'corpus sin generación',
               'limitacion':'Criterios funcionales redactados por el desarrollador; no equivalen a una auditoría independiente ni certifican verdad de todo el corpus. Tras corregir con estos casos, pasan a ser regresión.',
               'preguntas_individuales':len(PREGUNTAS),'dialogos':len(DIALOGOS),
               'turnos_evaluados':len(resultados),'cumplen':sum(r['cumple'] for r in resultados),'resultados':resultados}
    destino = BASE / 'evaluaciones'
    destino.mkdir(exist_ok=True)
    (destino/(etiqueta+'.json')).write_text(json.dumps(resumen,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Resultado:',resumen['cumplen'],'/',len(resultados),flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--etiqueta',default='regresion_actual')
    parser.add_argument('--real',action='store_true')
    parser.add_argument('--solo',nargs='*')
    args=parser.parse_args()
    ejecutar(args.etiqueta,args.real,args.solo)
