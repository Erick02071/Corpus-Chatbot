"""Comprueba un seguimiento híbrido con Ollama disponible y el primer turno real guardado."""
import json
import time
from dataclasses import asdict
from pathlib import Path

from chatbot import Chatbot
from ia_local import ModeloLocal

BASE = Path(__file__).parent / 'evaluaciones'


def main():
    modelo = ModeloLocal()
    if not modelo.disponible():
        raise SystemExit('No está disponible el modelo local; no se simula su respuesta.')
    anterior = json.loads((BASE / 'ollama_real_2026-12-03.json').read_text(encoding='utf-8'))['resultados'][0]
    bot = Chatbot(ruta_memoria=':memory:', modelo_local=modelo)
    llamadas = []
    original = modelo.responder
    def contar(*args, **kwargs):
        llamadas.append(True)
        return original(*args, **kwargs)
    modelo.responder = contar
    try:
        guardado = {k:v for k,v in anterior.items() if k not in {'pregunta','segundos'}}
        guardado['consulta_contexto'] = anterior['pregunta']
        guardado['version_usuario'] = ''
        bot.memoria.guardar_turno(bot.chat, anterior['pregunta'], guardado)
        bot.abrir_chat(bot.chat)
        pregunta = '¿Y si me quedo a oscuras?'
        inicio = time.perf_counter()
        resultado = bot.responder(pregunta)
        salida = {'modelo':modelo.modelo,'preparacion':'Primer turno real restaurado en SQLite temporal. Se comprueba la ruta híbrida con Ollama disponible; el seguimiento puede resolverse directamente sin invocarlo.',
                  'pregunta':pregunta,'segundos':round(time.perf_counter()-inicio,3),'llamadas_ollama':len(llamadas),**asdict(resultado)}
        (BASE / 'seguimiento_hibrido_final_2026-12-03.json').write_text(json.dumps(salida,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(salida,ensure_ascii=False),flush=True)
    finally:
        bot.memoria.conexion.close()


if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    main()
