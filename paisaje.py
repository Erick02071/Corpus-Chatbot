"""Fondo local: cada pregunta avanza un paso hacia el End."""
import base64
from functools import lru_cache
from pathlib import Path

FONDO = Path(__file__).parent / 'assets' / 'paisaje' / 'descenso.webp'
ETAPAS = ('Pradera', 'Subsuelo', 'Cuevas profundas', 'Nether', 'El End')
PREGUNTAS_HASTA_EL_END = 20


def recorrido(preguntas):
    paso = min(max(int(preguntas), 0), PREGUNTAS_HASTA_EL_END)
    return ETAPAS[min(paso // 5, 4)], paso * 100 / PREGUNTAS_HASTA_EL_END


@lru_cache(maxsize=1)
def imagen_local():
    return base64.b64encode(FONDO.read_bytes()).decode('ascii')


def estilo_paisaje(preguntas):
    _, posicion = recorrido(preguntas)
    return f'''<style>
.stApp {{
    background-image: linear-gradient(#101b2518, #101b2518), url("data:image/webp;base64,{imagen_local()}") !important;
    background-size: 100% 500% !important;
    background-position: center {posicion:g}% !important;
    background-repeat: no-repeat !important;
    background-attachment: fixed !important;
    transition: background-position 1.8s ease-in-out;
}}
[data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stHeader"] {{ background: transparent !important; }}
.world-bar, .welcome {{ background: #f5f8f0ed; border: 1px solid #dce4d7; border-radius: 12px; padding: 1rem 1.2rem; }}
.welcome {{ margin-top: 6vh; padding: 2.6rem 1.4rem; }}
.turn.assistant {{ background: #f5f8f0f5; border-radius: 4px 12px 12px 4px; padding: 1rem 1.2rem; box-shadow: 0 3px 15px #0000000f; }}
.turn.user {{ background: #eaf0e2f5; }}
[data-testid="stExpander"] {{ background: #f5f8f0f5; border-radius: 8px; }}
[data-testid="stBottom"] > div {{ background: transparent !important; }}
[data-testid="stChatInput"] {{ background: #f8faf5 !important; box-shadow: 0 4px 24px #00000026; }}
[data-testid="stImage"] {{ background: #f5f8f0ed; border-radius: 8px; padding: .6rem; }}
@media (prefers-reduced-motion: reduce) {{ .stApp {{ transition: none; }} }}
</style>'''
