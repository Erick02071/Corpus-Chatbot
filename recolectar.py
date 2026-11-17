"""Extrae títulos de preguntas de Minecraft Java desde la API de Arqade."""
import argparse
import csv
import gzip
import html
import json
import re
import time
from collections import Counter
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

API = "https://api.stackexchange.com/2.3/questions"
BASE = Path(__file__).resolve().parent
CAMPOS = (
    "topico", "intencion", "utterance", "palabras_clave", "idioma",
    "url", "id_pregunta", "autor", "url_autor", "licencia",
)

# El orden da prioridad a intenciones específicas cuando coinciden varias palabras.
REGLAS = {
    "hacer_portal_nether": r"nether portals?|portals? to (?:the )?nether|obsidian portals?",
    "buscar_diamantes": r"diamonds?|diamond ores?",
    "comerciar_aldeanos": r"villager trades?|trad(?:e|es|ing) with|emeralds?|librarians?|villagers?.*\btrad\w*",
    "sobrevivir_nether": r"nether|piglins?|ghasts?|blazes?|bastions?|withers? skeletons?",
    "encantar_equipo": r"enchant\w*|mending|anvils?|repair\w*|durability",
    "conseguir_comida": r"food|hunger|fish(?:ing)?|breeding|crops?|wheat|carrots?|potatoes?|cows?|chickens?|pigs?|sheep|cook\w*",
    "minar_recursos": r"ores?|mining|pickaxes?|iron|coal|copper|gold|quartz|lapis|smelt\w*|caves?|deepslate",
    "fabricar_construir": r"craft\w*|furnaces?|chests?|torches?|build\w*|shelter|bases?|blocks?|redstone|hoppers?|pistons?",
    "explorar_mundo": r"biomes?|villages?|maps?|compass\w*|coordinates?|explor\w*|strongholds?|end(?:er)?|elytra|structures?|seeds?",
    "sobrevivir_combates": r"surviv\w*|mobs?|spawn\w*|creepers?|zombies?|skeletons?|spiders?|armor|armour|swords?|shields?|damage|health|death|dying|attack\w*|fight\w*|hostile",
    "gestionar_granjas": r"farms?|farming|villagers?|grow\w*|harvest\w*|water|animals?",
}
PATRONES = {
    nombre: re.compile(rf"\b(?:{regla})\b", re.IGNORECASE)
    for nombre, regla in REGLAS.items()
}
EXCLUIR = re.compile(
    r"\b(?:mods?|modpack\w*|forge|fabric|plugins?|crash\w*|fps|"
    r"texture packs?|shaders?|resource packs?|command blocks?|commands?|"
    r"datapacks?|data packs?|multiplayer|servers?|creative mode|"
    r"bedrock edition|pocket edition|xbox|playstation)\b",
    re.IGNORECASE,
)
ETIQUETAS_EXCLUIDAS = {
    "minecraft-commands", "minecraft-mods", "minecraft-bedrock-edition",
    "minecraft-java-edition-server", "technical-issues", "minecraft-forge",
}


def pedir_pagina(hasta):
    consulta = urlencode({
        "site": "gaming",
        "tagged": "minecraft-java-edition",
        "sort": "creation",
        "order": "desc",
        "pagesize": 100,
        "max": hasta,
    })
    peticion = Request(
        f"{API}?{consulta}",
        headers={"User-Agent": "Corpus educativo Minecraft/1.0", "Accept-Encoding": "gzip"},
    )
    with urlopen(peticion, timeout=30) as respuesta:
        datos = respuesta.read()
        if respuesta.headers.get("Content-Encoding") == "gzip":
            datos = gzip.decompress(datos)
    return json.loads(datos)


def extraer(pregunta):
    frase = " ".join(html.unescape(pregunta["title"]).split())
    autor = pregunta.get("owner", {})
    return {
        "topico": "Minecraft Java Edition",
        "intencion": "",
        "utterance": frase,
        "palabras_clave": "",
        "idioma": "en",
        "url": pregunta["link"],
        "id_pregunta": pregunta["question_id"],
        "autor": html.unescape(autor.get("display_name", "")),
        "url_autor": autor.get("link", ""),
        "licencia": pregunta.get("content_license", ""),
    }


def anotar(fila, pregunta):
    frase = fila["utterance"]
    if EXCLUIR.search(frase) or ETIQUETAS_EXCLUIDAS.intersection(pregunta["tags"]):
        return None
    for intencion, patron in PATRONES.items():
        coincidencias = list(dict.fromkeys(patron.findall(frase.lower())))
        if not coincidencias:
            continue
        return {
            **fila,
            "topico": "Minecraft Java Edition / Supervivencia",
            "intencion": intencion,
            "palabras_clave": " | ".join(coincidencias),
        }
    return None


def recolectar(objetivo, salida, originales):
    ids = set()
    titulos = set()
    conteo = Counter()
    hasta = int(time.time())

    # La fecha de la última pregunta permite avanzar sin superar el límite de páginas.
    with (
        salida.open("x", encoding="utf-8-sig", newline="") as archivo,
        originales.open("x", encoding="utf-8-sig", newline="") as bruto,
    ):
        escritor = csv.DictWriter(archivo, fieldnames=CAMPOS)
        escritor_bruto = csv.DictWriter(bruto, fieldnames=CAMPOS)
        escritor.writeheader()
        escritor_bruto.writeheader()
        while len(titulos) < objetivo:
            datos = pedir_pagina(hasta)
            preguntas = datos["items"]
            for pregunta in preguntas:
                id_pregunta = pregunta["question_id"]
                if id_pregunta in ids:
                    continue
                ids.add(id_pregunta)
                fila = extraer(pregunta)
                llave = re.sub(r"[^\w]+", " ", fila["utterance"].casefold()).strip()
                if llave in titulos:
                    continue
                titulos.add(llave)
                escritor_bruto.writerow(fila)
                anotada = anotar(fila, pregunta)
                if anotada is not None:
                    escritor.writerow(anotada)
                    conteo[anotada["intencion"]] += 1
                if len(titulos) == objetivo:
                    break
            archivo.flush()
            bruto.flush()
            print(f"Originales: {len(titulos)} | anotadas: {sum(conteo.values())}", flush=True)
            if len(titulos) == objetivo or len(preguntas) < 100:
                break
            if datos.get("quota_remaining") == 0:
                print("Se agotó la cuota de la API. Se conservó el corpus parcial.")
                break
            siguiente = preguntas[-1]["creation_date"]
            if siguiente >= hasta:
                raise RuntimeError("La API no avanzó a una fecha anterior.")
            hasta = siguiente
            time.sleep(max(0.35, datos.get("backoff", 0)))
    return conteo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--objetivo", type=int, default=3500)
    parser.add_argument("--salida", type=Path, default=BASE / "corpus_anotado.csv")
    parser.add_argument("--originales", type=Path, default=BASE / "preguntas_arqade.csv")
    args = parser.parse_args()
    if args.objetivo < 1:
        parser.error("--objetivo debe ser mayor que cero")
    if args.salida.resolve() == args.originales.resolve():
        parser.error("los dos archivos de salida deben tener rutas distintas")
    if args.salida.exists() or args.originales.exists():
        parser.error("un archivo de salida ya existe. Indica una ruta nueva")
    conteo = recolectar(args.objetivo, args.salida, args.originales)
    print(f"\nTotal anotado: {sum(conteo.values())} preguntas")
    for intencion, cantidad in conteo.most_common():
        print(f"  {intencion}: {cantidad}")
    print(f"\nCSV: {args.salida}")
    print(f"Originales: {args.originales}")


if __name__ == "__main__":
    main()
