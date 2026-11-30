# Ampliación de fuentes

Se verificó acceso a la API de **Arqade / Stack Exchange** y se recopilaron 255
preguntas distintas con sus respuestas aceptadas completas. Se combinaron tres
consultas de hasta 100 preguntas: votos, actividad y creación, con deduplicación.
Esto no implica que las 255 preguntas sean nuevas respecto al corpus anterior.

`arqade_aceptadas.json` conserva los objetos originales de pregunta y respuesta:
texto, identificadores, autores, enlaces a perfiles, fechas y `content_license`.
Son aportaciones de sus respectivos autores, bajo la licencia CC BY-SA indicada
individualmente por la API. La aceptación de una respuesta no certifica su vigencia.

Las 255 entradas son material **pendiente de revisión**, no respuestas activadas.
Cinco síntesis se revisaron y añadieron a `conocimientos_complementarios.json`:
orientación en cuevas, obsidiana y explosiones, inventario al morir, experiencia y
búsqueda de fortalezas con ojos de Ender. Se excluyeron de las síntesis las cifras
antiguas de distribución de fortalezas y controles de barcas desactualizados.
Las síntesis mantienen autor, publicación y licencia de la respuesta de origen.
El chat muestra la atribución dentro de «Fuentes y contexto».

Para repetir la recopilación: `python ampliar_fuentes.py` (requiere internet).
El archivo se reemplaza con la nueva muestra. El script respeta `backoff` y cuota.

Fuentes comprobadas:

- https://gaming.stackexchange.com/questions/tagged/minecraft-java-edition
- https://api.stackexchange.com/docs/advanced-search
- https://api.stackexchange.com/docs/answers-by-ids
- https://gaming.stackexchange.com/help/licensing
- https://creativecommons.org/licenses/by-sa/4.0/

Minecraft Forum, sección Java/Survival, se pudo consultar como referencia en la
búsqueda web, pero devolvió HTTP 403 al intentar acceder con el recolector.
No se intentó eludir ese bloqueo. No se incorporaron publicaciones de ese foro.
