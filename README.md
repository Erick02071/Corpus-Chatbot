# Compañero Minecraft

Chat de Minecraft con supervivencia, atajos, trucos y bugs documentados.
Corpus de Java y modo opcional de IA local para ampliar la conversación.
Interfaz en Streamlit,
respuestas directas y memoria local. Se ejecuta sin conexión después de instalar
sus dependencias. Las fuentes externas y los enlaces de búsqueda requieren internet.

## Mostrar el corpus al profesor

Abre [presentacion/guia_corpus.html](presentacion/guia_corpus.html) en el navegador
desde tu copia local. Incluye el recorrido de archivos, el desglose del corpus
activo, ejemplos anotados, trazas reales y un guion oral de 8 a 10 minutos.
La guía funciona sin internet; abrir sus fuentes externas sí requiere conexión.
En GitHub puedes descargar el proyecto y abrir el HTML localmente.

El [inventario](presentacion/inventario_corpus.json) y las
[muestras anotadas](presentacion/ejemplos_anotados.json) son evidencias generadas;
no añaden preguntas a la base ni contienen conversaciones personales. Para
regenerarlos desde los archivos actuales: `python preparar_presentacion_corpus.py`.
La documentación de diseño inicial se conserva identificada como histórica.

## Ejecutar

Abre una terminal en la carpeta del repositorio:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Abre la dirección local que muestra Streamlit, normalmente http://localhost:8501.

Para usarlo en terminal:

```powershell
python chatbot.py
python chatbot.py --pregunta "¿Cómo hago un portal al Nether?" --detalle
```

En terminal puedes escribir ayuda, reiniciar o salir. Ctrl+C también termina el
programa. Reiniciar crea otra conversación y conserva los datos aprendidos.

## Conversación y memoria

Escribe tus preguntas libremente. El asistente responde en el chat y puede pedir
un dato concreto cuando le falte contexto. Las respuestas llevan referencias
consultables en el panel Fuentes y contexto.

Ejemplos para probar:

- ¿Dónde encuentro diamantes?
- ¿Cómo hago un portal al Nether?
- ¿Cómo reproduzco aldeanos?
- ¿Y qué comida necesitan?
- Aprende que mi base está en X=100, Y=64, Z=200.
- ¿Dónde está mi base?
- ¿Cómo hago una pizza?

La última consulta se reconoce como ajena al tema, recibe una respuesta con humor
y un enlace de búsqueda. El bot identifica las peticiones sobre ediciones o
modificaciones que quedan fuera de la base actual.

La memoria distingue tres funciones:

1. Guarda conversaciones y su contexto para reabrirlas desde la barra lateral.
2. Registra datos que enseñas mediante «aprende que…» o «recuerda que…». Los
   muestra identificados como Aprendido de ti.
3. Aprende asociaciones entre una forma de preguntar y una respuesta cuando
   marcas Me sirvió o confirmas que te ayudó. Una corrección negativa retira esa
   asociación. La respuesta debe ser informativa y pertenecer a la base disponible.

Las consultas por sí solas aumentan el historial. Los conocimientos personales
crecen cuando aportas un dato, y las asociaciones crecen cuando confirmas utilidad.
El árbol de decisión se ajusta al corpus al iniciar; las nuevas memorias se
consultan aparte y no se presentan como una actualización automática de ese árbol.

### Dónde se guarda

La base SQLite está en data/memoria.sqlite3, dentro del proyecto. Conserva la carpeta
data al mover o respaldar el proyecto para mantener la memoria local.
La base de memoria queda excluida de Git.

La interfaz crea un espacio de memoria mediante el parámetro espacio de la URL.
Conserva la dirección completa para recuperar ese espacio después de recargar o
reiniciar el servidor. El enlace completo permite acceder al mismo espacio;
compártelo solo cuando quieras compartir esa memoria. Otros espacios usan
conversaciones y datos separados.

La terminal utiliza el espacio local por defecto. Puedes usar el mismo espacio
del navegador con la opción --espacio seguida de su identificador.

En Streamlit Community Cloud, el almacenamiento local puede perderse al recrear
o reiniciar la instancia. Para garantizar persistencia en un despliegue remoto
haría falta una base de datos externa. En tu computadora la memoria permanece en
el archivo SQLite mientras conserves ese archivo.

## Base documental y fuentes

La extracción inicial obtuvo 5,000 títulos únicos de preguntas de
[Arqade](https://gaming.stackexchange.com/questions/tagged/minecraft-java-edition)
mediante la [API de Stack Exchange](https://api.stackexchange.com/docs/questions).
Las etapas de filtrado, revisión y traducción dejaron 344 registros preparados,
de los cuales el motor excluye un borrador y utiliza 343.

conocimientos_basicos.json añade diez síntesis documentadas para consultas
básicas. Su procedencia se identifica como ampliacion_documentada. Las preguntas
del foro conservan su origen corpus_arqade, sus enlaces y las licencias disponibles
en los archivos de fuentes.

Algunas publicaciones describen versiones antiguas. Las notas de versión se
conservan en Fuentes y contexto. Ante incompatibilidades o falta de respaldo, el
asistente pide contexto o reconoce la limitación. Su cobertura depende del corpus.

## Temas de la materia

La aplicación concreta de funciones, programación funcional, lambdas, recursión,
reglas lógicas, intenciones, árboles de decisión, procesamiento de texto y memoria
se explica en [temas_aplicados.md](temas_aplicados.md).

Para inspeccionar el árbol aprendido:

```powershell
python explicar_modelo.py
```

## Comprobar el proyecto

```powershell
python -m unittest discover -s . -p "test_*.py"
python evaluar_chatbot.py
```

Las pruebas cubren respuestas sin menús, cambios de tema, memoria al reabrir,
aislamiento entre espacios, aprendizaje de expresiones y la interfaz web.
La evaluación de desarrollo usa consultas redactadas por el asistente y empleadas
para ajustar el motor. Sus resultados no equivalen a exactitud sobre usuarios
independientes ni verifican todas las mecánicas de Minecraft.

## Estructura principal

| Archivo | Función |
|---|---|
| app.py | Interfaz, historial y acceso al espacio de memoria |
| chatbot.py | Normalización, reglas, recuperación y respuesta directa |
| reglas_chat.py | Predicados de conversación, alcance y personalidad |
| memoria.py | Persistencia SQLite por espacio |
| conocimientos_basicos.json | Ampliación documentada de consultas básicas |
| corpus_espanol_preparado.csv | Consultas revisadas y sus identificadores |
| respuestas.csv | Respuestas y fuentes del corpus |
| explicar_modelo.py | Inspección del árbol de intenciones |
| temas_aplicados.md | Correspondencia entre temas y código |

Los recolectores, datos originales y decisiones de revisión se conservan para
explicar el proceso académico. Los documentos arquitectura_corpus.md,
revision_corpus.md, preparacion_espanol.md y preparacion_respuestas.md describen
esas etapas.

## Respuestas ilustradas y ampliación del corpus

El chat muestra hasta tres iconos relacionados con la pregunta y el tema de una
respuesta respaldada. Por ejemplo, diamantes muestra un diamante y la invocación
del Wither muestra al Wither. No añade imágenes arbitrarias a mensajes fuera de
tema ni a respuestas que no puede confirmar. La selección reconoce nombres en
inglés y alias en español de los elementos más habituales.

Los 544 PNG de `assets/minecraft` están guardados localmente y funcionan sin
internet. Proceden de los ZIP públicos de Minecraft ID List. Son iconos clásicos,
no un catálogo completo de versiones recientes. Fuentes y derechos se documentan
en `assets/minecraft/CREDITOS.md` y en «Fuentes y contexto» del chat.
`python descargar_imagenes.py` permite volver a descargarlos y crear el catálogo.

La nueva recopilación de Arqade contiene 255 preguntas con respuestas aceptadas,
conservadas para revisión en `fuentes_complementarias/arqade_aceptadas.json`.
No se cuentan como 255 respuestas nuevas activadas ni como preguntas necesariamente
distintas del corpus previo. Cinco síntesis revisadas en español se incorporan
desde `conocimientos_complementarios.json`, con atribución a los autores originales.
Antes de la ampliación enciclopédica, la base disponía de 1244 registros utilizables: 343 del corpus previo, 10 básicos,
5 complementarios, 24 técnicos, 68 de recetas y materiales, 8 referencias sobre criaturas
y exploración, 4 recomendaciones documentadas y 782 recetas por producto del catálogo Java 1.21.1. Este último contiene
1470 variantes de receta y 1333 objetos; no son frases raspadas de un foro.
El vocabulario inicial reconocía 3581 formas en español e inglés, con nombres de recursos oficiales. Para renovar la muestra: `python ampliar_fuentes.py`.

## Bugs, trucos y atajos

La recopilación temática de Arqade añade 415 preguntas con respuestas completas
para revisión. No son 415 conocimientos activados ni necesariamente nuevos frente
a otras muestras. Para repetirla: `python ampliar_fuentes.py --temas`.

`conocimientos_tecnicos.json` activa 24 síntesis revisadas: atajos de depuración,
capturas, organización del inventario, trucos y seis bugs con corrección oficial
documentada en Java 26.3. Se conservan las fuentes y atribuciones por respuesta.
Los bugs se presentan como registros históricos, sin afirmar que sigan activos.
Los casos no comprobados piden versión y descripción; la clonación de Creativo
no se presenta como un método de duplicación en Supervivencia.

Ejemplos: «¿Cómo veo las hitboxes?», «¿Cómo paso objetos rápido a un cofre?»,
«¿Qué es MC-4?» o «¿Cómo duplicar diamantes con un bug?».
El último ejemplo pedirá información para verificar el caso.
Se aceptan versiones como 1.21.2, 26.3 y 24w06a. No se garantiza cobertura total.
El proceso y sus límites están en `fuentes_complementarias/bugs_trucos_atajos.md`.

## Enlaces de Chunkbase

Puedes pegar un enlace HTTPS de Seed Map con semilla numérica en el chat. El bot
lo reconoce y ofrece «Abrir mapa en Chunkbase», conservando sus parámetros.
La semilla queda en el historial privado de ese espacio, no en el código del
proyecto. El mapa externo requiere internet.

Esta función no descarga el mapa ni calcula posiciones de estructuras. Chunkbase
es una herramienta interactiva, no un foro ni un corpus de coordenadas estáticas.
Sus términos restringen copiar, redistribuir y reproducir el servicio, por lo que
se incorpora como referencia externa, sin recolectar masivamente sus datos.
Comprueba en el sitio la edición, la versión de generación y la dimensión.

- [Seed Map y su documentación](https://www.chunkbase.com/apps/seed-map)
- [Condiciones del sitio](https://www.chunkbase.com/terms-of-use)

## GitHub y despliegue

Repositorio: https://github.com/Erick02071/Corpus-Chatbot
Rama del proyecto: codex/minecraft-chatbot

En Streamlit Community Cloud selecciona ese repositorio, la rama y app.py como
archivo principal. Las dependencias se instalan desde requirements.txt.
La configuración visual está en .streamlit/config.toml.

[Guía oficial de despliegue](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

## Vocabulario y recetas

`juego.py` reconoce más de 900 formas de nombres e identificadores mediante el catálogo
local, un registro de criaturas y alias revisados en español e inglés. Reconocer
un nombre no equivale a tener una respuesta sobre todas sus propiedades. Un término
no cubierto pide contexto en lugar de etiquetarse automáticamente como ajeno al juego.

Las recetas se resuelven por objeto, material e intención de fabricación, antes de
buscar respuestas del foro. Incluyen herramientas, armaduras y objetos básicos.
La netherita usa reglas distintas para Java 1.16–1.19.4 y desde 1.20. Las respuestas
cortas como «de netherita» o «el material es de netherita» completan la pregunta
anterior; el contexto se guarda también al recargar la conversación.

Esta ampliación no es un modelo generativo ni cubre cualquier palabra o receta
nueva. Si falta una receta, no se sustituye por una respuesta de minería. Las fuentes
se muestran por respuesta; los créditos del registro están en `catalogo_juego/CREDITOS.md`.

## Conversación con IA local e historial

La barra lateral muestra y permite buscar las conversaciones del espacio actual.
El chat abierto queda en la dirección; un componente local recuerda el espacio
de este navegador al volver a abrir la dirección principal. Los turnos se guardan
en SQLite y se mantienen separados entre espacios. Borrar los datos del navegador
no borra SQLite, pero puede perder el enlace a ese historial; conserva su dirección.

La aplicación detecta Ollama y `qwen3:4b-instruct` cuando están instalados. La instalación
y la descarga inicial requieren internet; después la generación utiliza únicamente
la API local de Ollama. Sin modelo, sigue funcionando el corpus y la interfaz muestra
ese modo. Las respuestas generadas sin referencias válidas se descartan. Las recetas estructuradas se responden directamente.

La configuración, comandos de instalación y límites están en [GUIA_IA_LOCAL.md](GUIA_IA_LOCAL.md).
No se garantiza el conocimiento completo de Minecraft ni la exactitud de todas las
respuestas del modelo. Las pruebas con respuestas simuladas no prueban su calidad factual.

## Fondo que acompaña la conversación

El paisaje local avanza con cada pregunta: pradera, subsuelo, cuevas, Nether y End.
Llega al End tras 20 preguntas y permanece allí. Al seleccionar un chat se recupera
su progreso; un chat nuevo vuelve a la superficie. No depende del desplazamiento
del ratón ni necesita internet. El recorrido es visual, no una representación
geográfica de las dimensiones. Los mensajes mantienen paneles claros y el fondo
respeta la preferencia de reducir movimiento.

Recurso y prompt: [assets/paisaje/LEEME.md](assets/paisaje/LEEME.md).

## Recomendaciones rápidas

`conocimientos_recomendaciones.json` incorpora cuatro síntesis con guías oficiales:
materiales para una primera construcción, combinaciones estéticas, prioridades de
supervivencia y equipo para explorar el Overworld. `recomendaciones.py` reconoce
solicitudes naturales de consejo y cambios de tema en preguntas de seguimiento.
Estas respuestas se entregan directamente, sin esperar a Ollama. No se presentan
como recetas obligatorias ni se aplican automáticamente a expediciones especializadas.
El resto de preguntas que pasan por generación local siguen dependiendo de la
velocidad del modelo y del hardware. No se realizó un nuevo raspado masivo.

## Ampliación enciclopédica del 2 de diciembre de 2026

La base anterior de 1244 registros se conserva. Se añaden 2986 fichas estructuradas,
1882 fragmentos de Minecraft Wiki en español y 8 extractos breves de guías oficiales:
6120 registros en total. Se recopilaron 648 artículos de la Wiki; se excluyeron
secciones de historial, galerías, navegación y referencias del índice de respuestas.
Son registros y fragmentos, no 6120 preguntas independientes revisadas a mano.

Las fichas cubren biomas, alimentos, bloques, herramientas, objetos, encantamientos
y medidas de entidades de Java 26.1. Los recuentos de biomas tienen referencias
separadas para Java 1.21.1, 1.21.11 y 26.1. Las preguntas sobre recuentos y propiedades
identificadas, y las definiciones de artículos reconocidos, se responden directamente
sin esperar al modelo. El modelo recibe ahora primero la referencia seleccionada
por el motor, con fragmentos más extensos para no perder datos importantes.

No es conocimiento exhaustivo ni equivale a estar actualizado a cualquier versión.
La Wiki puede contener información histórica y no todos los datos se han comprobado
manualmente. Las respuestas muestran revisión, fuente y límites de versión.
Las recetas, el corpus de foros, las imágenes y el historial siguen utilizándose.

Procedencia, licencias y reconstrucción: [fuentes_ampliadas/CREDITOS.md](fuentes_ampliadas/CREDITOS.md).

## Evaluación funcional del 3 de diciembre de 2026

Se revisaron 50 preguntas nuevas y seis conversaciones de seguimiento (20 turnos),
además de doce preguntas de reserva. Los casos utilizados para corregir el motor
se conservan como regresión; sus resultados no equivalen a precisión independiente
ni certifican conocer todo Minecraft. Los resultados originales, las correcciones
y la comprobación real de Ollama se conservan en `evaluaciones/`.

```powershell
python evaluar_conversaciones.py
python evaluar_reserva.py
python informe_evaluacion.py
```

Se mejoraron plurales, variantes regionales, cambios de material y versión, memoria
personal, propiedades, selección de fuentes y separación entre definiciones y
recetas. Bedrock y mods se tratan como límites de la documentación disponible, no
como temas ajenos al juego. Se añadieron cuatro síntesis documentadas (6124 registros
locales en total); no se realizó un nuevo raspado masivo en esta revisión.

El informe distingue respuestas directas, aclaraciones, abstenciones y generación.
El modelo local sigue pudiendo tardar y equivocarse; no se declara una precisión
global a partir de coincidencias de palabras o de estos casos de desarrollo.
