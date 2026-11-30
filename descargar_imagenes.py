"""Descarga y conserva los iconos publicados en la API de Minecraft ID List."""
import hashlib
import io
import json
import zipfile
from pathlib import Path
from urllib.request import Request, urlopen

BASE = Path(__file__).resolve().parent
ORIGEN = 'https://minecraft-ids.grahamedgecombe.com/'


def descargar(nombre):
    with urlopen(Request(ORIGEN + nombre, headers={'User-Agent': 'CorpusMinecraftEducativo/2.0'}), timeout=40) as r:
        return r.read()


def main():
    carpeta = BASE / 'assets' / 'minecraft'
    carpeta.mkdir(parents=True, exist_ok=True)
    manifiesto = []
    for grupo in ('items', 'entities'):
        datos = json.loads(descargar(grupo + '.json'))
        # Cachear los archivos evita volver a consumir ancho de banda del proveedor.
        cache = BASE / 'data' / 'descargas'
        cache.mkdir(parents=True, exist_ok=True)
        comprimido = cache / (grupo + '.zip')
        if not comprimido.exists():
            comprimido.write_bytes(descargar(grupo + '.zip'))
        with zipfile.ZipFile(io.BytesIO(comprimido.read_bytes())) as paquete:
            nombres = {Path(n).name: n for n in paquete.namelist() if n.endswith('.png')}
            for dato in datos:
                if grupo == 'items' and dato.get('meta', 0) != 0:
                    continue
                nombre = f"{dato['type']}-{dato.get('meta', 0)}.png" if grupo == 'items' else f"{dato['type']}.png"
                if nombre not in nombres:
                    continue
                archivo = grupo + '-' + nombre
                contenido = paquete.read(nombres[nombre])
                if not contenido.startswith(b'\x89PNG\r\n\x1a\n'):
                    raise ValueError('El archivo descargado no es PNG: ' + nombre)
                (carpeta / archivo).write_bytes(contenido)
                manifiesto.append({'id': dato['text_type'], 'nombre': dato['name'], 'grupo': grupo,
                                   'archivo': archivo, 'sha256': hashlib.sha256(contenido).hexdigest(),
                                   'fuente': ORIGEN + 'api', 'derechos': 'Mojang; consultar assets/minecraft/CREDITOS.md'})
    (carpeta / 'catalogo.json').write_text(json.dumps(manifiesto, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f'{len(manifiesto)} imágenes locales catalogadas.')


if __name__ == '__main__':
    main()
