# Corpus para un chatbot de Minecraft

El tema es **supervivencia en Minecraft Java Edition**. El corpus se recolecta de
[Arqade](https://gaming.stackexchange.com/questions/tagged/minecraft-java-edition)
mediante la [API pública de Stack Exchange](https://api.stackexchange.com/docs/questions).

## Prototipo en terminal

Desde la carpeta ChatbotMinecraft:

```powershell
python -m pip install -r requirements.txt
python chatbot.py
```

Escribe una consulta en español, por ejemplo `¿Cómo consigo lapislázuli?`.
Si el bot muestra consultas relacionadas, elige su número. Puedes indicar la
versión en tu pregunta. Los comandos son `ayuda`, `reiniciar` y `salir`.
El programa termina también con Ctrl+C o fin de entrada.

Para una consulta única:

```powershell
python chatbot.py --pregunta "¿Cómo vuelo con elytra?" --detalle
```

El motor compara palabras y fragmentos de caracteres mediante TF-IDF, normaliza
algunos sinónimos y restringe las coincidencias por objetos o criaturas mencionados.
La similitud sirve para recuperar consultas; no es una probabilidad de que la
respuesta sea verdadera. Los umbrales son iniciales y necesitan evaluación con
preguntas nuevas. La intención se obtiene de la consulta recuperada.

Las coincidencias ambiguas muestran opciones. Las respuestas mantienen su enlace
de origen y señalan la verificación de versión pendiente. El texto marcado como
borrador se excluye, por lo que se cargan 343 respuestas. La memoria conserva la
versión y una consulta pendiente durante la sesión. Si una aclaración no permite
encontrar una solución nueva, lo indica y permite consultar la fuente.

## Interfaz en Streamlit

Desde la carpeta del proyecto:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Abre la dirección local que muestra Streamlit, normalmente http://localhost:8501.
Puedes escribir una pregunta, usar un ejemplo inicial o pulsar una consulta
relacionada. La barra lateral permite indicar la versión y comenzar una conversación
nueva. Cada sesión del navegador conserva su propio historial y su propio bot.
El historial se conserva durante la sesión y puede perderse al recargar o cerrar
la conexión. La aplicación no necesita claves de API para responder.

La interfaz utiliza fondo claro, tonos verdes discretos y tipografía DM Sans cuando
está disponible, con una fuente local de respaldo. Los mensajes se muestran sin
avatares ni stickers. El texto se escapa antes de incluirlo en HTML.

## Publicar desde GitHub

El repositorio de destino es https://github.com/Erick02071/Corpus-Chatbot.
Si la aplicación está en la raíz del repositorio, selecciona `app.py` como archivo
principal al crear la aplicación en Streamlit Community Cloud. Selecciona también
la rama donde se subieron los archivos. La nube instalará requirements.txt.

Para ejecutar la interfaz se necesitan app.py, chatbot.py, requirements.txt,
corpus_espanol_preparado.csv y respuestas.csv. El repositorio incluye también
el corpus de origen, documentación, recolectores y decisiones para explicar el
proceso académico. El tema visual se configura en .streamlit/config.toml.

Guía oficial de despliegue:
https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy

Para comprobar los casos de regresión:

```powershell
python -m unittest discover -s . -p test_chatbot.py
```

Para repetir las 30 consultas de desarrollo y guardar sus resultados:

```powershell
python evaluar_chatbot.py
```

El informe se guarda en `evaluacion_desarrollo.json`. Estas consultas fueron
redactadas por el asistente y usadas durante el ajuste, por lo que sus resultados
no equivalen a exactitud sobre preguntas independientes de usuarios. Una consulta
de recuperación cumple si obtiene una respuesta prevista o incluye una candidata
pertinente entre las opciones. Esta comprobación tampoco valida las mecánicas ni
la vigencia de las fuentes.

El motor también reconoce algunas expresiones cotidianas y errores frecuentes,
como `alas`, `elitras`, `lapis lazuli` y `enchant`. Las consultas que mencionan
explícitamente Bedrock, peticiones de instalar mods, un portal al cielo o joyería
se separan del ámbito de supervivencia vanilla en Java. Esta detección cubre casos
concretos y todavía puede fallar con otras formulaciones.

Desde esta carpeta, ejecuta el recolector con Python. Usa solo la biblioteca estándar.

```powershell
python recolectar.py --objetivo 5000
```

Cada fila contiene el título original en inglés (`utterance`), el tópico, la
intención, las palabras clave, el idioma, el identificador y el enlace de la
pregunta, además del autor y la licencia que informa la API. Los títulos provienen
de sus autores en Arqade. Consulta la
[licencia de las contribuciones](https://gaming.stackexchange.com/help/licensing)
y conserva la atribución si compartes el CSV.

El programa elimina títulos duplicados y los guarda en `preguntas_arqade.csv`.
En `corpus_anotado.csv` guarda el subconjunto que coincide con las reglas de
supervivencia. Las reglas excluyen señales de mods, servidores, errores técnicos
y comandos. Las etiquetas son automáticas y pueden necesitar correcciones.
El CSV conserva el inglés original para que una traducción futura pueda guardarse
en una columna independiente.

La personalidad propuesta para el chatbot es la de un compañero que explica en
español, da pasos cortos y pregunta la versión del juego cuando corresponda.

## Archivos de trabajo posteriores

La arquitectura está en `arquitectura_corpus.md`. La revisión y traducción se
documentan en `revision_corpus.md` y `preparacion_espanol.md`.

La revisión de contexto en español conserva 344 consultas en
`corpus_espanol_preparado.csv`. Nueve registros adicionales se excluyeron al
consultar sus cuerpos. `respuestas.csv` tiene una fila por consulta y 344 textos
redactados: 225 respuestas informativas y 119 aclaraciones. Los estados distinguen
síntesis respaldadas por fuentes, respuestas de versiones históricas y un borrador.
La vigencia se debe contrastar para la versión de Minecraft que vaya a atender el bot.
El detalle está en `preparacion_respuestas.md`.
