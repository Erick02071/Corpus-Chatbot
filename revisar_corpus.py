"""Aplica decisiones de revisión de títulos al corpus inicial de 819 preguntas."""
import csv
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
ENTRADA = BASE / "corpus_anotado.csv"

# Los números corresponden al orden del CSV original, comenzando en cero.
APROBACIONES = {
    "buscar_diamantes": "46 133 214 440 487 614 813",
    "hacer_portal_nether": "148 320 355 397 435 453 542 622 792",
    "comerciar_aldeanos": "10 58 75 110 126 137 176 234 266 272 274 328 365 381 544 602 642 644 654 706 715",
    "sobrevivir_nether": "112 134 136 153 260 292 293 340 345 403 443 457 485 506 513 529 605 627 665 719",
    "encantar_equipo": "33 104 163 185 212 220 256 275 277 288 318 366 551 570 574 589 598 610 625 639 647 667 679 694 710 711",
    "conseguir_comida": "363 503 509 714 766",
    "minar_recursos": "331 356 409 458 466 510 600 612 630 692 762 778",
    "fabricar_construir": "24 39 41 57 91 94 100 102 205 227 247 258 352 360 361 362 380 383 404 411 428 504 562 566 567 585 631 633 649 676 752 756 776",
    "explorar_mundo": "13 37 50 92 109 170 174 213 233 268 283 298 322 336 338 349 354 358 370 382 395 447 460 464 568 593 613 628 689 709 713 722 744 745 779 789 804 814",
    "sobrevivir_combates": "9 14 17 19 20 29 43 48 56 60 65 83 90 120 141 142 144 145 146 172 177 180 192 196 201 215 218 222 223 225 226 229 242 243 250 261 271 289 299 323 326 337 353 359 364 377 396 422 424 439 475 499 515 534 537 550 594 607 609 617 619 624 641 650 652 656 659 681 683 690 696 699 700 701 703 705 737 738 764 775 796 797 806 810 811 815",
    "gestionar_granjas": "3 31 64 69 103 129 149 188 191 208 235 238 280 285 290 291 307 313 321 333 335 400 406 430 469 530 548 559 578 580 591 595 616 618 623 653 658 660 662 668 671 675 698 731 754 772 791",
}

DESCARTES = {
    "programacion_comandos_personalizacion":
        "0 6 26 30 34 35 36 38 40 53 62 73 77 79 85 95 101 107 118 121 123 128 130 132 135 140 143 165 184 189 195 204 210 230 231 237 239 241 246 255 257 269 270 276 281 284 286 287 294 300 301 305 308 317 319 324 325 332 342 343 348 357 368 372 373 376 378 388 390 410 419 425 426 427 429 433 455 471 476 477 479 480 482 484 492 493 501 502 508 514 519 523 532 539 553 569 579 584 611 621 632 636 638 645 651 661 666 669 674 688 704 707 708 712 721 723 728 734 757 758 769 771 793 801 803",
    "mods_servidores_ediciones":
        "22 42 63 115 147 166 168 232 262 346 405 463 468 491 573 693 753 805",
    "archivos_instalacion_rendimiento":
        "96 117 119 160 175 190 221 254 278 327 339 344 350 450 494 500 507 517 526 634 657 742 784 786 788",
    "circuitos_y_granjas_avanzados":
        "21 23 25 28 47 55 68 72 78 87 89 99 105 114 122 125 127 151 156 158 171 178 179 187 203 209 217 228 236 240 248 267 296 302 304 310 316 330 351 371 379 384 387 389 398 401 407 408 413 414 415 417 418 420 423 432 434 436 438 441 446 449 452 456 467 470 478 483 488 489 511 512 520 522 525 528 535 538 541 545 549 555 556 560 575 588 590 596 597 601 604 606 608 626 629 643 648 672 677 682 686 691 695 697 717 725 727 730 733 739 740 741 743 747 748 759 763 765 770 774 777 780 781 790 795 798 799 809 812 817",
}

MOTIVOS = {
    "programacion_comandos_personalizacion": "El título solicita programación, comandos, personalización o manipulación ajena al alcance inicial.",
    "mods_servidores_ediciones": "El título trata de mods, servidores, PvP específico, creativo u otra edición fuera del alcance inicial.",
    "archivos_instalacion_rendimiento": "El título trata de archivos, configuración técnica o recuperación de mundos fuera del alcance inicial.",
    "circuitos_y_granjas_avanzados": "La consulta requiere circuitos o automatizaciones avanzadas que exceden las granjas y mecanismos básicos del alcance inicial.",
}


def main():
    contenido = ENTRADA.read_bytes()
    with ENTRADA.open(encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo)
        campos = list(lector.fieldnames)
        filas = list(lector)
    if len(filas) != 819:
        raise ValueError("Las decisiones corresponden al corpus inicial de 819 títulos.")
    mapa = {}
    for intencion, indices in APROBACIONES.items():
        for indice in map(int, indices.split()):
            if indice in mapa:
                raise ValueError(f"Decisión duplicada: {indice}")
            mapa[indice] = ("aprobado", intencion, "Consulta admitida por su título. La respuesta y la versión se verificarán posteriormente.")
    for motivo, indices in DESCARTES.items():
        for indice in map(int, indices.split()):
            if indice in mapa:
                raise ValueError(f"Decisión duplicada: {indice}")
            mapa[indice] = ("descartado", "", MOTIVOS[motivo])

    # La instantánea vincula las decisiones con títulos e identificadores concretos.
    ruta_decisiones = BASE / "decisiones_revision.json"
    if ruta_decisiones.exists():
        anterior = json.loads(ruta_decisiones.read_text(encoding="utf-8"))
        if anterior["sha256_entrada"] != hashlib.sha256(contenido).hexdigest():
            raise ValueError("El CSV original cambió. Las decisiones deben revisarse antes de aplicar.")
    ruta_contexto = BASE / "decisiones_contexto.json"
    contexto = json.loads(ruta_contexto.read_text(encoding="utf-8")) if ruta_contexto.exists() else {}
    decisiones = []
    vistos = {}
    for indice, fila in enumerate(filas):
        estado, intencion, observacion = mapa.get(indice, (
            "pendiente", "", "El título necesita contexto del cuerpo de la publicación para decidir alcance e intención.",
        ))
        metodo = "revision_semantica_titulo"
        if fila["id_pregunta"] in contexto:
            decision = contexto[fila["id_pregunta"]]
            if decision["utterance"] != fila["utterance"]:
                raise ValueError("La decisión de contexto corresponde a otro título")
            estado = decision["estado_revision"]
            intencion = decision["intencion_revisada"]
            observacion = decision["observaciones"]
            metodo = decision["metodo_revision"]
        llave = re.sub(r"[^\w]+", " ", fila["utterance"].casefold()).strip()
        if llave in vistos:
            estado, intencion = "descartado", ""
            observacion = f"Título duplicado al ignorar mayúsculas y puntuación. Se conserva la pregunta {vistos[llave]}."
        else:
            vistos[llave] = fila["id_pregunta"]
        decisiones.append({
            "id_pregunta": fila["id_pregunta"], "utterance": fila["utterance"],
            "estado_revision": estado, "intencion_revisada": intencion,
            "observaciones": observacion,
        })
        fila.update({
            "intencion_original": fila["intencion"],
            "intencion": intencion,
            "estado_revision": estado,
            "observaciones": observacion,
            "metodo_revision": metodo,
        })
    ruta_decisiones.write_text(json.dumps({
        "sha256_entrada": hashlib.sha256(contenido).hexdigest(),
        "decisiones": decisiones,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    campos += ["intencion_original", "estado_revision", "observaciones", "metodo_revision"]
    for nombre, seleccion in (
        ("corpus_revisado.csv", filas),
        ("corpus_aprobado.csv", [f for f in filas if f["estado_revision"] == "aprobado"]),
    ):
        with (BASE / nombre).open("w", encoding="utf-8-sig", newline="") as archivo:
            escritor = csv.DictWriter(archivo, fieldnames=campos)
            escritor.writeheader()
            escritor.writerows(seleccion)
    resumen = {
        "total": len(filas),
        "estados": dict(Counter(f["estado_revision"] for f in filas)),
        "intenciones_aprobadas": dict(Counter(f["intencion"] for f in filas if f["estado_revision"] == "aprobado")),
        "intenciones_corregidas": sum(f["estado_revision"] == "aprobado" and f["intencion"] != f["intencion_original"] for f in filas),
    }
    (BASE / "resumen_revision.json").write_text(json.dumps(resumen, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(resumen, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
