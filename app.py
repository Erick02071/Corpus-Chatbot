"""Chat de Minecraft con historial y memoria local persistente."""
import hashlib
import html
import os
import re
from pathlib import Path
from uuid import uuid4

import streamlit as st
import streamlit.components.v1 as componentes

from chatbot import Chatbot, REVISION_MOTOR
from imagenes import imagenes_relacionadas, imagenes_de_respuesta
from ia_local import ModeloLocal
from paisaje import estilo_paisaje, recorrido
from reglas_chat import es_version

recordar_espacio = componentes.declare_component('minecraft_espacio', path=str(Path(__file__).parent / 'componentes' / 'espacio'))

ESTILO = """
<style>
:root { --forest: #305d39; --ink: #24362a; --muted: #657366; --line: #dce4d7; }
.stApp { background-color: #263329; }
.stApp { color: var(--ink); }
.stApp, button, input, textarea { font-family: 'Segoe UI', Arial, sans-serif; }
.block-container { max-width: 860px; padding-top: 2.3rem; padding-bottom: 3rem; }
[data-testid="stSidebar"] { background: #eef2e8; border-right: 1px solid var(--line); }
[data-testid="stSidebar"] .stButton > button { background: transparent; border-color: #d1dccb; }
[data-testid="stSidebar"] .stButton > button:hover { background: #e1ead9; border-color: #79956d; }
[data-testid="stSidebar"] .stButton > button[kind="primary"] { background: var(--forest); color: white; border-color: var(--forest); }
h1 { color: var(--ink); font-size: clamp(2rem, 5vw, 3rem) !important; font-weight: 700 !important; letter-spacing: -.045em; }
h2, h3 { font-weight: 600 !important; }
.brand { display: flex; align-items: center; gap: .8rem; padding-bottom: 1.4rem; }
.brand strong { display: block; font-size: 1.05rem; letter-spacing: -.02em; }
.brand small { color: var(--muted); font-size: .72rem; letter-spacing: .12em; text-transform: uppercase; }
/* Un bloque de césped dibujado con CSS; funciona también sin internet. */
.grass-block { display: block; flex: 0 0 auto; width: 38px; height: 38px; border: 2px solid #38542d;
    background: linear-gradient(90deg, transparent 50%, #ffffff12 50%) 0 0 / 12px 100%,
    linear-gradient(#80a94c 0 22%, #547d35 22% 39%, #8b6648 39% 70%, #70513c 70%);
    box-shadow: 3px 3px 0 #c8d3bd; image-rendering: pixelated; }
.world-bar { display: flex; align-items: center; justify-content: space-between; gap: 1rem;
    padding: .75rem 0; border-bottom: 1px solid var(--line); font-size: .72rem;
    letter-spacing: .13em; text-transform: uppercase; color: var(--muted); }
.world-label { display: flex; align-items: center; gap: .55rem; }
.world-label::before { content: ''; width: 8px; height: 8px; background: #6a933e; }
.welcome { padding: 9vh 0 2.8rem; text-align: center; }
.welcome .grass-block { width: 62px; height: 62px; margin: 0 auto 1.8rem; box-shadow: 6px 6px 0 #e0e7d8; }
.welcome .eyebrow { color: #55733e; font-size: .72rem; font-weight: 600; letter-spacing: .19em; text-transform: uppercase; }
.welcome h1 { margin-top: .5rem; padding-bottom: .7rem; }
.welcome p { color: var(--muted); font-size: 1.02rem; line-height: 1.8; max-width: 480px; margin: 0 auto; }
.topic-tags { display: flex; justify-content: center; flex-wrap: wrap; gap: .55rem; margin-top: 1.7rem; }
.topic-tags span { font-size: .75rem; padding: .4rem .75rem; color: #53634c; border: 1px solid var(--line); border-radius: 4px; background: #f1f5eb; }
.terrain { height: 7px; max-width: 150px; margin: 2.7rem auto 0;
    background: repeating-linear-gradient(90deg, #72904e 0 15px, #a8bc88 15px 30px, #d5dfc4 30px 45px); }
.turn { margin: 1.3rem 0; color: var(--ink); }
.turn.user { background: #eaf0e2; padding: .85rem 1.15rem; border: 1px solid #dbe5d0;
    border-radius: 12px 12px 3px 12px; width: fit-content; max-width: 82%; margin-inline-start: auto; }
.turn.assistant { padding: .5rem 0 1rem 1rem; border-left: 3px solid #9bb77a; }
.turn .author { font-size: .74rem; font-weight: 600; color: #57724a; margin-bottom: .45rem; }
.turn .body { white-space: pre-wrap; overflow-wrap: anywhere; line-height: 1.8; font-size: 1rem; }
[data-testid="stImage"] img { image-rendering: pixelated; }
[data-testid="stBottom"] > div { background: #afd394; }
[data-testid="stChatInput"] { border-radius: 10px; border: 1px solid #b9c9ac; background: #ffffff; box-shadow: 0 4px 18px #34482a08; }
[data-testid="stChatInput"]:focus-within { border-color: #557c3e; }
.stButton > button, .stLinkButton a { border-radius: 5px; text-align: left; }
@media (max-width: 600px) {
    .block-container { padding-top: 1rem; }
    .turn.user { max-width: 94%; }
    .welcome { padding-top: 4vh; }
    .world-bar { font-size: .62rem; letter-spacing: .08em; }
}
</style>
"""


def cargar_historial():
    historial = []
    for turno in st.session_state.bot.memoria.turnos(st.session_state.bot.chat):
        historial.append({'rol': 'user', 'texto': turno['pregunta']})
        historial.append({'rol': 'assistant', **turno['resultado']})
    st.session_state.historial = historial
    st.session_state.version_usuario = st.session_state.bot.version
    st.query_params['chat'] = st.session_state.bot.chat


def iniciar_sesion():
    propietario = hashlib.sha256(st.query_params.get('espacio', '').encode()).hexdigest()
    if 'bot' not in st.session_state or getattr(st.session_state.bot, 'revision', '') != REVISION_MOTOR or st.session_state.bot.memoria.usuario != propietario:
        chat_anterior = st.session_state.bot.chat if 'bot' in st.session_state else ''
        if 'bot' in st.session_state:
            st.session_state.bot.memoria.conexion.close()
        espacio = st.query_params.get('espacio', '')
        if not re.fullmatch(r'[a-f0-9]{32}', espacio):
            espacio = uuid4().hex
            st.query_params['espacio'] = espacio
        usuario = hashlib.sha256(espacio.encode()).hexdigest()
        st.session_state.bot = Chatbot(usuario=usuario)
        if os.environ.get('MINECRAFT_IA_LOCAL', '1') != '0':
            candidato = ModeloLocal()
            if candidato.disponible():
                st.session_state.bot.modelo_local = candidato
        todos = st.session_state.bot.memoria.chats()
        chats = [c for c in todos if c['cantidad_turnos']]
        solicitado = st.query_params.get('chat', '')
        if solicitado in {c['id'] for c in todos}:
            st.session_state.bot.abrir_chat(solicitado)
        elif chat_anterior in {c['id'] for c in todos}:
            st.session_state.bot.abrir_chat(chat_anterior)
        elif chats:
            st.session_state.bot.abrir_chat(chats[0]['id'])
        cargar_historial()


def reiniciar():
    st.session_state.bot.reiniciar()
    st.session_state.buscar_chats = ''
    cargar_historial()


def abrir_chat(identificador):
    st.session_state.bot.abrir_chat(identificador)
    cargar_historial()


def enviar_entrada():
    texto = st.session_state.entrada_chat
    if texto and texto.strip():
        st.session_state.entrada_pendiente = texto


def cambiar_version():
    version = st.session_state.version_usuario.strip()
    if not version or es_version(version):
        st.session_state.bot.version = version.lower()


def marcar_util():
    if st.session_state.bot.marcar_util():
        st.session_state.ultima_util = len(st.session_state.historial)


def comprobar_modelo():
    candidato = ModeloLocal()
    st.session_state.bot.modelo_local = candidato if candidato.disponible() else None
    st.session_state.estado_ia = 'IA local conectada.' if st.session_state.bot.modelo_local else 'Falta preparar el modelo local. Consulta la guía de instalación del proyecto.'


def main():
    st.set_page_config(page_title='Compañero Minecraft', layout='centered', initial_sidebar_state='expanded')
    st.markdown(ESTILO, unsafe_allow_html=True)
    espacio = st.query_params.get('espacio', '')
    recordado = recordar_espacio(espacio=espacio, key='espacio_navegador', default=None)
    if not re.fullmatch(r'[a-f0-9]{32}', espacio):
        if isinstance(recordado, dict) and re.fullmatch(r'[a-f0-9]{32}', recordado.get('espacio', '')):
            st.query_params['espacio'] = recordado['espacio']
        else:
            st.caption('Abriendo tus conversaciones…')
            st.stop()
    try:
        iniciar_sesion()
        if st.session_state.pop('sincronizar_historial', False):
            cargar_historial()
    except (OSError, ValueError) as error:
        st.error(f'No se pudo abrir el chat. {error}')
        st.stop()

    bot = st.session_state.bot
    preguntas = sum(m['rol'] == 'user' for m in st.session_state.historial)
    escenario, progreso = recorrido(preguntas)
    st.markdown(estilo_paisaje(preguntas), unsafe_allow_html=True)
    with st.sidebar:
        st.markdown('<div class="brand"><span class="grass-block" aria-hidden="true"></span>'
                    '<div><strong>Compañero Minecraft</strong><small>Tu guía de supervivencia</small></div></div>', unsafe_allow_html=True)
        st.button('Nuevo chat', key='nuevo_chat', on_click=reiniciar, use_container_width=True, type='primary')
        st.caption(f'Recorrido · {escenario}')
        st.progress(int(progreso), text='Superficie → End')
        st.caption('Conversaciones')
        if isinstance(recordado, dict) and not recordado.get('persistente', True):
            st.caption('El navegador no permite recordar este espacio. Conserva el enlace para volver a tus chats.')
        busqueda = st.text_input('Buscar conversaciones', key='buscar_chats', placeholder='Buscar en el historial').strip().casefold()
        conversaciones = [c for c in bot.memoria.chats() if c['cantidad_turnos'] or c['id'] == bot.chat]
        visibles = [c for c in conversaciones if not busqueda or busqueda in c['titulo'].casefold()]
        with st.container(height=300, border=False):
            for chat in visibles:
                st.button(chat['titulo'], key='chat_' + chat['id'], on_click=abrir_chat,
                          args=(chat['id'],), use_container_width=True,
                          type='primary' if chat['id'] == bot.chat else 'secondary',
                          help='Conversación actual' if chat['id'] == bot.chat else 'Retomar conversación')
            if not visibles:
                st.caption('No hay conversaciones que coincidan.')
        st.divider()
        st.caption('IA local activa' if bot.modelo_local else 'Respuestas del corpus local')
        if not bot.modelo_local:
            st.button('Comprobar IA local', on_click=comprobar_modelo)
        if st.session_state.get('estado_ia'):
            st.caption(st.session_state.estado_ia)
        st.text_input('Versión de Minecraft', key='version_usuario',
                      placeholder='Opcional: 1.21.2 o 26.3', on_change=cambiar_version)
        version = st.session_state.version_usuario.strip()
        if version and not es_version(version):
            st.caption('Usa un formato como 1.21.2, 26.3 o 24w06a.')
        with st.expander('Memoria de este espacio'):
            resumen = bot.memoria.resumen()
            st.write(f"Datos que me enseñaste: {resumen['datos']}")
            st.write(f"Formas de preguntar aprendidas: {resumen['expresiones']}")
            st.caption('Puedes escribir «aprende que mi base está en X=100, Y=64, Z=200». '
                       'Conserva esta dirección para volver a tu espacio de memoria.')
        with st.expander('Acerca del chat'):
            st.write('Con IA local puedes conversar sobre Minecraft usando el historial y las referencias disponibles. '
                     'El corpus revisado se centra en Java. Las respuestas generadas se identifican y pueden contener errores.' if bot.modelo_local else
                     'Ayuda de Minecraft Java: supervivencia, atajos, trucos y bugs documentados. Basada en Arqade '
                     'y documentación oficial. Las respuestas incluyen sus fuentes.')
            st.caption('Los datos que enseñas se identifican como tuyos. Una consulta que no esté '
                       'cubierta puede necesitar más contexto o una fuente nueva.')

    etiqueta_juego = 'Minecraft' if bot.modelo_local else 'Minecraft Java'
    st.markdown(f'<div class="world-bar"><span class="world-label">{etiqueta_juego}</span>'
                '<span>Explora · Construye · Sobrevive</span></div>', unsafe_allow_html=True)
    if not st.session_state.historial and not st.session_state.get('entrada_pendiente'):
        st.markdown('<div class="welcome"><span class="grass-block" aria-hidden="true"></span>'
                    '<div class="eyebrow">Cada aventura empieza con un bloque</div>'
                    '<h1>¿Qué construimos hoy?</h1>'
                    '<p>De tu primer refugio a tu próxima aventura en el Nether. '
                    'Pregunta y exploremos Minecraft juntos.</p>'
                    '<div class="topic-tags"><span>Supervivencia</span><span>Construcción</span>'
                    '<span>Exploración</span></div><div class="terrain" aria-hidden="true"></div></div>',
                    unsafe_allow_html=True)

    for indice, mensaje in enumerate(st.session_state.historial):
        usuario = mensaje['rol'] == 'user'
        autor = 'Tú' if usuario else 'Compañero Minecraft'
        texto = mensaje.get('texto', '')
        clase = 'user' if usuario else 'assistant'
        st.markdown(f'<div class="turn {clase}"><div class="author">{autor}</div>'
                    f'<div class="body">{html.escape(texto)}</div></div>', unsafe_allow_html=True)
        if usuario:
            continue
        fila = bot.filas[bot.indices[mensaje['id_respuesta']]] if mensaje.get('id_respuesta') in bot.indices else None
        imagenes = []
        if fila and mensaje.get('estado') != 'version_sin_verificar':
            pregunta = mensaje.get('consulta_contexto') or (st.session_state.historial[indice - 1]['texto'] if indice else '')
            imagenes = imagenes_de_respuesta(pregunta, fila)
        elif mensaje.get('origen') == 'modelo_local':
            pregunta = mensaje.get('consulta_contexto') or (st.session_state.historial[indice - 1]['texto'] if indice else '')
            imagenes = imagenes_relacionadas(pregunta)
        if imagenes:
            for columna, imagen in zip(st.columns(3), imagenes):
                with columna:
                    st.image(str(imagen['ruta']), width=88, caption=imagen['nombre'])
        if mensaje.get('origen') == 'enseñado_por_usuario':
            st.caption('Aprendido de ti')
        if mensaje.get('enlace_recomendado'):
            etiqueta = 'Abrir mapa en Chunkbase' if mensaje.get('estado') == 'referencia_mapa' else 'Buscar sobre este tema'
            st.link_button(etiqueta, mensaje['enlace_recomendado'])
        fuentes = list(dict.fromkeys([mensaje.get('fuente', ''), *mensaje.get('fuentes', [])]))
        fuentes = [f for f in fuentes if f]
        if fuentes or mensaje.get('nota'):
            with st.expander('Fuentes y contexto', expanded=False):
                for numero, fuente in enumerate(fuentes, 1):
                    st.link_button('Consultar fuente' if len(fuentes) == 1 else f'Consultar fuente {numero}', fuente)
                if mensaje.get('nota'):
                    st.caption(mensaje['nota'])
                for credito in mensaje.get('atribuciones', []):
                    st.markdown(f"Referencia de [{html.escape(credito['autor'])}]({credito['url_autor'] or credito['url']}) en {html.escape(credito.get('sitio', 'Arqade'))} · {credito['licencia']} · [Original]({credito['url']})")
                if fila:
                    for credito in fila.get('atribuciones', []):
                        autor = html.escape(credito['autor'])
                        st.markdown(f"Síntesis de [{autor}]({credito['url_autor'] or credito['url']}) en {html.escape(credito.get('sitio', 'Arqade'))} · {credito['licencia']} · [Original]({credito['url']})")
                if imagenes:
                    st.markdown('Imágenes: [Minecraft ID List](https://minecraft-ids.grahamedgecombe.com/api). '
                                'Contenido del juego © Mojang. Iconos clásicos de referencia.')
        if indice == len(st.session_state.historial) - 1 and mensaje.get('id_respuesta') in bot.indices:
            fila = bot.filas[bot.indices[mensaje['id_respuesta']]]
            if fila['tipo_respuesta'] == 'informativa':
                if st.session_state.get('ultima_util') == len(st.session_state.historial):
                    st.caption('Gracias. Recordaré esta forma de preguntar.')
                else:
                    st.button('Me sirvió', key=f'util_{bot.chat}_{indice}', on_click=marcar_util)

    st.chat_input('Pregunta sobre Minecraft...', key='entrada_chat', on_submit=enviar_entrada,
                  max_chars=2000, disabled=bool(st.session_state.get('entrada_pendiente')))
    pendiente = st.session_state.pop('entrada_pendiente', '')
    if pendiente:
        st.markdown('<div class="turn user"><div class="author">Tú</div>'
                    f'<div class="body">{html.escape(pendiente)}</div></div>', unsafe_allow_html=True)
        with st.spinner('Preparando la respuesta en tu equipo…'):
            bot.responder(pendiente)
        st.session_state.sincronizar_historial = True
        st.rerun()


if __name__ == '__main__':
    main()
