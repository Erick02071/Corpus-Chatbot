# Fuentes de la ampliación

Recopilación: 2 de diciembre de 2026. Los archivos preparados se utilizan localmente,
sin consultar estas páginas durante las preguntas.

## Minecraft Wiki en español

API pública: <https://es.minecraft.wiki/api.php>. Se descargaron 648 artículos,
con pausas de 600 ms por trabajador, dos trabajadores, `maxlag=5` y reintentos
limitados. Se consultaron `robots.txt` y los derechos declarados por la API.

Licencia declarada: **CC BY-NC-SA 3.0**,
<https://creativecommons.org/licenses/by-nc-sa/3.0/>. Estos textos y sus adaptaciones
no reciben una licencia distinta por estar en este repositorio. Conserva atribución,
uso no comercial y compartir igual según la licencia. La aplicación muestra los
créditos junto a las respuestas. No se incluyen imágenes de la Wiki en esta descarga.

`registros_wiki.json` conserva título, URL de revisión, fecha, autoría colectiva,
licencia y enlace al historial de colaboradores por fragmento. Transformaciones:
texto plano, división por secciones y párrafos, eliminación de galerías, historial,
referencias y navegación. Algunos artículos se limitan a los primeros 14000 caracteres;
no se afirma descargar la Wiki completa. La muestra combina temas fundamentales y
una selección repartida por los títulos disponibles. No constituye una revisión
manual de exactitud ni confirma vigencia en todas las versiones del juego.

## PrismarineJS / minecraft-data

Datos del paquete `minecraft-data@3.117.0`, proyecto
<https://github.com/PrismarineJS/minecraft-data>, licencia MIT declarada por el proyecto.
Se conservaron tablas de Java 26.1 de bloques, objetos, alimentos, encantamientos,
biomas y entidades. Las fichas son transformaciones de sus campos, no respuestas
inventadas por un modelo. Cada registro enlaza su tabla de origen.

Los recuentos se calculan de las tablas de biomas. Java 1.21.1 hereda `pc/1.20.5`
según `dataPaths.json`; Java 1.21.11 y 26.1 tienen tablas propias. Se separa The Void
de los biomas naturales. Esto no representa el número de regiones de una semilla.

Los nombres españoles proceden de etiquetas de recursos oficiales Java 1.21.1,
ya documentados en `catalogo_juego/origen_idiomas.json`. Los identificadores que no
tienen esa traducción conservan su nombre inglés. Los recursos y nombres de Mojang
no reciben la licencia MIT de PrismarineJS.

## Guías oficiales de Minecraft

`registros_oficiales.json` contiene ocho extractos de hasta 180 palabras por guía
de <https://www.minecraft.net/es-es/article/>. Se eliminaron menús, pie de página y
publicidad del artículo. Se conserva URL y título; los textos mantienen los derechos
de Mojang/Microsoft y no se publican los artículos completos. Algunas rutas probadas
no existían o no tenían texto utilizable y no se incorporaron al corpus.

## Repetir la preparación

Con Node.js 18 o superior y Python, desde la carpeta del proyecto:

```powershell
node recopilar_wiki.mjs
node recopilar_oficial.mjs
python -m pip install beautifulsoup4
python preparar_ampliacion.py
```

La última orden requiere además el paquete `data/minecraft-data-3.117.0.tgz` y los
idiomas originales de `data/idiomas_fuente/`, conservados en este equipo. Si necesitas
recuperar el paquete: `npm pack minecraft-data@3.117.0 --ignore-scripts --pack-destination data`.
Los recursos de idioma se identifican por sus URL y hashes en el archivo de procedencia.
Los originales descargados permanecen en `data/`, excluido de Git. Las preguntas,
conversaciones y datos personales no forman parte de los archivos publicados.
