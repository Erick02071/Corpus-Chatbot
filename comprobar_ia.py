"""Comprueba que Ollama y el modelo estén disponibles sin pedir servicios externos."""
import json
from pathlib import Path

from ia_local import ModeloLocal


def main():
    cliente = ModeloLocal()
    try:
        modelos = cliente.modelos()
    except OSError:
        print('No se puede conectar con Ollama. Abre Ollama o ejecuta: ollama serve')
        return 1
    if cliente.modelo not in modelos:
        print(f'Falta el modelo {cliente.modelo}. Descarga inicial: ollama pull {cliente.modelo}')
        return 1
    print(f'Modelo local disponible: {cliente.modelo}')
    datos = json.loads((Path(__file__).parent / 'conocimientos_mundo.json').read_text(encoding='utf-8'))
    dato = next(d for d in datos if d['id'] == 'mundo-warden')
    resultado = cliente.responder('¿Qué es el Warden?', [], [dato], '')
    if not resultado['fuentes']:
        print('El modelo respondió, pero no citó la referencia. Revisa su configuración.')
        return 1
    print(resultado['respuesta'])
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
