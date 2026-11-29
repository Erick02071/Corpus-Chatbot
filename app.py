"""Chat de Minecraft con historial y memoria local persistente."""
import hashlib
import html
import re
from uuid import uuid4

import streamlit as st

from chatbot import Chatbot
from reglas_chat import es_version

ESTILO = """
<style>
.stApp { background: #ffffff; color: #242424; }
.stApp, button, input, textarea { font-family: 'Segoe UI', Arial, sans-serif; }
.block-container { max-width: 820px; padding-top: 2rem; padding-bottom: 3rem; }
[data-testid="stSidebar"] { background: #f7f7f8; border-right: 1px solid #ececec; }
h1 { font-size: 2rem !important; font-weight: 600 !important; letter-spacing: -.04em; }
h2, h3 { font-weight: 600 !important; }
.turn { margin: 1.2rem 0; color: #242424; }
.turn.user { background: #f1f1f1; padding: .85rem 1.15rem; border-radius: 18px;
    width: fit-content; max-width: 82%; margin-inline-start: auto; }
.turn.assistant { padding: .5rem 0 1rem; }
.turn .author { font-size: .78rem; font-weight: 600; color: #737373; margin-bottom: .45rem; }
.turn .body { white-space: pre-wrap; overflow-wrap: anywhere; line-height: 1.75; font-size: 1rem; }
.welcome { padding: 12vh 0 2rem; text-align: center; }
.welcome p { color: #737373; font-size: 1.05rem; }
[data-testid="stChatInput"] { border-radius: 22px; border-color: #dfdfdf; background: #f6f6f6; }
.stButton > button { border-radius: 10px; text-align: left; }
@media (max-width: 600px) {
    .block-container { padding-top: 1rem; }
    .turn.user { max-width: 94%; }
    .welcome { padding-top: 5vh; }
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


def iniciar_sesion():
    if 'bot' not in st.session_state:
        espacio = st.query_params.get('espacio', '')
        if not re.fullmatch(r'[a-f0-9]{32}', espacio):
            espacio = uuid4().hex
            st.query_params['espacio'] = espacio
        usuario = hashlib.sha256(espacio.encode()).hexdigest()
        st.session_state.bot = Chatbot(usuario=usuario)
        chats = [c for c in st.session_state.bot.memoria.chats() if c['titulo'] != 'Nueva conversación']
        if chats:
            st.session_state.bot.abrir_chat(chats[0]['id'])
        cargar_historial()


def reiniciar():
    st.session_state.bot.reiniciar()
    cargar_historial()


def abrir_chat(identificador):
    st.session_state.bot.abrir_chat(identificador)
    cargar_historial()


def enviar_entrada():
    texto = st.session_state.entrada_chat
    if texto and texto.strip():
        st.session_state.bot.responder(texto)
        cargar_historial()


def cambiar_version():
    version = st.session_state.version_usuario.strip()
    if not version or es_version(version):
        st.session_state.bot.version = version.lower()


def marcar_util():
    if st.session_state.bot.marcar_util():
        st.session_state.ultima_util = len(st.session_state.historial)


def main():
    st.set_page_config(page_title='Compañero Minecraft', layout='centered')
    st.markdown(ESTILO, unsafe_allow_html=True)
    try:
        iniciar_sesion()
    except (OSError, ValueError) as error:
        st.error(f'No se pudo abrir el chat. {error}')
        st.stop()

    bot = st.session_state.bot
    with st.sidebar:
        st.subheader('Compañero Minecraft')
        st.button('Nueva conversación', key='nuevo_chat', on_click=reiniciar, use_container_width=True)
        st.caption('Conversaciones')
        for chat in bot.memoria.chats():
            if chat['titulo'] != 'Nueva conversación':
                st.button(chat['titulo'], key='chat_' + chat['id'], on_click=abrir_chat,
                          args=(chat['id'],), use_container_width=True)
        st.divider()
        st.text_input('Versión de Minecraft Java', key='version_usuario',
                      placeholder='Opcional, por ejemplo 1.21.2', on_change=cambiar_version)
        version = st.session_state.version_usuario.strip()
        if version and not es_version(version):
            st.caption('Usa un formato como 1.21.2 o 24w06a.')
        with st.expander('Memoria de este espacio'):
            resumen = bot.memoria.resumen()
            st.write(f"Datos que me enseñaste: {resumen['datos']}")
            st.write(f"Formas de preguntar aprendidas: {resumen['expresiones']}")
            st.caption('Puedes escribir «aprende que mi base está en X=100, Y=64, Z=200». '
                       'Conserva esta dirección para volver a tu espacio de memoria.')
        with st.expander('Acerca del chat'):
            st.write('Ayuda de supervivencia en Minecraft Java basada en preguntas de Arqade '
                     'y una ampliación básica documentada. Las respuestas incluyen sus fuentes.')
            st.caption('Los datos que enseñas se identifican como tuyos. Una consulta que no esté '
                       'cubierta puede necesitar más contexto o una fuente nueva.')

    if not st.session_state.historial:
        st.markdown('<div class="welcome"><h1>¿Qué construimos hoy?</h1>'
                    '<p>Tu compañero para explorar y sobrevivir en Minecraft.</p></div>', unsafe_allow_html=True)
    else:
        st.caption('Minecraft Java · Conversación')

    for indice, mensaje in enumerate(st.session_state.historial):
        usuario = mensaje['rol'] == 'user'
        autor = 'Tú' if usuario else 'Compañero Minecraft'
        texto = mensaje.get('texto', '')
        clase = 'user' if usuario else 'assistant'
        st.markdown(f'<div class="turn {clase}"><div class="author">{autor}</div>'
                    f'<div class="body">{html.escape(texto)}</div></div>', unsafe_allow_html=True)
        if usuario:
            continue
        if mensaje.get('origen') == 'enseñado_por_usuario':
            st.caption('Aprendido de ti')
        if mensaje.get('enlace_recomendado'):
            st.link_button('Buscar sobre este tema', mensaje['enlace_recomendado'])
        fuentes = list(dict.fromkeys([mensaje.get('fuente', ''), *mensaje.get('fuentes', [])]))
        fuentes = [f for f in fuentes if f]
        if fuentes or mensaje.get('nota'):
            with st.expander('Fuentes y contexto', expanded=False):
                for numero, fuente in enumerate(fuentes, 1):
                    st.link_button('Consultar fuente' if len(fuentes) == 1 else f'Consultar fuente {numero}', fuente)
                if mensaje.get('nota'):
                    st.caption(mensaje['nota'])
        if indice == len(st.session_state.historial) - 1 and mensaje.get('id_respuesta') in bot.indices:
            fila = bot.filas[bot.indices[mensaje['id_respuesta']]]
            if fila['tipo_respuesta'] == 'informativa':
                if st.session_state.get('ultima_util') == len(st.session_state.historial):
                    st.caption('Gracias. Recordaré esta forma de preguntar.')
                else:
                    st.button('Me sirvió', key=f'util_{bot.chat}_{indice}', on_click=marcar_util)

    st.chat_input('Pregunta sobre Minecraft...', key='entrada_chat', on_submit=enviar_entrada, max_chars=2000)


if __name__ == '__main__':
    main()
