"""Interfaz de conversación de Minecraft Java Edition con Streamlit."""
import html
import re

import streamlit as st

from chatbot import Chatbot


ESTILO = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');
:root { color-scheme: light; }
.stApp { background: #f5f6f3; }
html, body, [class*="css"], .stApp, button, input, textarea {
    font-family: 'DM Sans', sans-serif;
}
.block-container { max-width: 920px; padding-top: 3rem; padding-bottom: 3rem; }
[data-testid="stSidebar"] { background: #e9ede7; border-right: 1px solid #d5ddd3; }
h1 { font-weight: 600 !important; letter-spacing: -.045em; font-size: 2.5rem !important; }
h2, h3 { letter-spacing: -.025em; }
.intro { color: #526155; font-size: 1.02rem; line-height: 1.6; margin-bottom: 2rem; }
.turn { margin: 1rem 0 .35rem; padding: 1.15rem 1.35rem; border-radius: 12px;
    border: 1px solid #dce2d8; color: #25382c; background: #fff; }
.turn.user { background: #e8eee6; margin-left: 2.5rem; border-color: #dce4d8; }
.turn .author { font-size: .73rem; font-weight: 700; color: #526655;
    text-transform: uppercase; letter-spacing: .09em; margin-bottom: .55rem; }
.turn .body { white-space: pre-wrap; overflow-wrap: anywhere; line-height: 1.65; font-size: .98rem; }
[data-testid="stChatInput"] { border-color: #abbca8; border-radius: 12px; }
.stButton > button { border-radius: 8px; }
@media (max-width: 600px) {
    .block-container { padding-top: 1.5rem; }
    h1 { font-size: 2rem !important; }
    .turn.user { margin-left: .5rem; }
    .turn { padding: 1rem; }
}
</style>
"""


def iniciar_sesion():
    if 'bot' not in st.session_state:
        st.session_state.bot = Chatbot()
        st.session_state.historial = []
        st.session_state.version_usuario = ''


def reiniciar():
    st.session_state.bot.reiniciar()
    st.session_state.historial = []
    st.session_state.version_usuario = ''


def enviar(texto, etiqueta=None):
    resultado = st.session_state.bot.responder(texto)
    st.session_state.historial.append({'rol': 'user', 'texto': etiqueta or texto})
    st.session_state.historial.append({'rol': 'assistant', 'texto': resultado.texto,
                                     'fuente': resultado.fuente, 'opciones': resultado.opciones})
    st.session_state.version_usuario = st.session_state.bot.version


def cambiar_version():
    texto = st.session_state.version_usuario.strip()
    if not texto or re.fullmatch(r'(?:1\.\d+(?:\.\d+)?|\d{2}w\d{2}[a-z])', texto.lower()):
        st.session_state.bot.version = texto.lower()


def enviar_entrada():
    texto = st.session_state.entrada_chat
    if texto and texto.strip():
        enviar(texto)


def main():
    st.set_page_config(page_title='Guía de Minecraft Java', layout='centered')
    st.markdown(ESTILO, unsafe_allow_html=True)
    try:
        iniciar_sesion()
    except (OSError, ValueError) as error:
        st.error(f'No se pudo cargar el asistente. {error}')
        st.stop()

    with st.sidebar:
        st.subheader('Minecraft Java')
        st.caption('Supervivencia para principiantes')
        st.button('Nueva conversación', on_click=reiniciar, use_container_width=True)
        st.divider()
        st.text_input('Tu versión de Minecraft', key='version_usuario',
                      placeholder='Por ejemplo, 1.21.2', on_change=cambiar_version,
                      help='Es opcional. Ayuda a distinguir instrucciones de versiones diferentes.')
        version = st.session_state.version_usuario.strip()
        if version and not re.fullmatch(r'(?:1\.\d+(?:\.\d+)?|\d{2}w\d{2}[a-z])', version.lower()):
            st.warning('Escribe una versión como 1.21.2 o una snapshot como 24w06a.')
        with st.expander('Sobre el asistente'):
            st.write('Responde a partir de consultas de Arqade sobre Minecraft Java sin modificaciones. '
                     'Puede pedirte detalles o mostrar preguntas relacionadas para precisar tu duda.')
            st.write('Algunas fuentes corresponden a versiones antiguas. La respuesta indica cuando '
                     'su compatibilidad todavía necesita comprobarse.')

    st.title('Tu guía de supervivencia')
    st.markdown('<p class="intro">Pregunta sobre recursos, aldeanos, equipo o exploración en Minecraft Java.</p>',
                unsafe_allow_html=True)

    if not st.session_state.historial:
        st.write('¿Por dónde quieres empezar?')
        ejemplos = ['¿Cómo vuelo con las élitros?', '¿Cómo consigo lapislázuli?',
                    '¿Por qué mis aldeanos no se reproducen?']
        for indice, ejemplo in enumerate(ejemplos):
            st.button(ejemplo, key=f'ejemplo_{indice}', on_click=enviar, args=(ejemplo,),
                      use_container_width=True)

    for indice, mensaje in enumerate(st.session_state.historial):
        usuario = mensaje['rol'] == 'user'
        autor = 'Tú' if usuario else 'Asistente'
        clase = 'user' if usuario else 'assistant'
        # El texto del usuario y el corpus se escapan antes de introducirlos en HTML.
        st.markdown(f'<div class="turn {clase}"><div class="author">{autor}</div>'
                    f'<div class="body">{html.escape(mensaje["texto"])}</div></div>', unsafe_allow_html=True)
        if mensaje.get('fuente'):
            st.link_button('Consultar fuente', mensaje['fuente'])
        if indice == len(st.session_state.historial) - 1:
            for numero, opcion in enumerate(mensaje.get('opciones', ()), 1):
                st.button(opcion, key=f'opcion_{indice}_{numero}', on_click=enviar,
                          args=(str(numero), opcion), use_container_width=True)

    st.chat_input('Escribe tu pregunta sobre Minecraft Java', max_chars=1200,
                  key='entrada_chat', on_submit=enviar_entrada)


if __name__ == '__main__':
    main()
