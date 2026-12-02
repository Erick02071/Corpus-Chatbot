# Minecraft con IA local

El proyecto tiene dos modos de respuesta. El corpus local funciona sin un modelo
adicional. El modo de IA utiliza Ollama y un modelo instalado en el equipo para
redactar respuestas más amplias, con historial reciente, datos que le enseñaste
y referencias recuperadas del corpus. No necesita una API de pago.

## Preparación inicial con internet

1. Instala [Ollama para Windows](https://ollama.com/download/windows).
2. Abre una terminal nueva y ejecuta:

```powershell
ollama pull qwen3:4b-instruct
```

3. Abre Ollama. Si no se inició su servicio, ejecuta `ollama serve` en otra terminal.
4. Desde la carpeta del chatbot, comprueba la instalación:

```powershell
python comprobar_ia.py
python -m streamlit run app.py
```

Si la aplicación ya estaba abierta, usa «Comprobar IA local» en la barra izquierda.
La indicación debe cambiar a «IA local activa». Una vez instalados el programa y
el modelo, las respuestas y el historial funcionan sin conexión. Los enlaces de
referencia y Chunkbase sí requieren internet para abrirse.

El equipo revisado dispone de aproximadamente 12 GB de RAM y un Intel i3-10110U
con gráficos integrados. Se utiliza un modelo de instrucciones de 4B con referencias obligatorias. Tanto el
modelo pequeño como el de 4B cometieron errores al responder sin documentos;
puede tardar en responder y no iguala la calidad o velocidad de servicios grandes.
Puedes elegir otro modelo ya instalado mediante `MINECRAFT_MODELO_LOCAL`.
`MINECRAFT_IA_LOCAL=0` desactiva la detección de IA y mantiene el corpus.

## Qué se conserva y qué se verifica

El modelo responde sobre Minecraft y puede distinguir ediciones, mods y versiones
cuando el usuario los indica. Las recetas estructuradas y los datos personales
identificados se mantienen como respuestas directas. Los temas explícitamente
ajenos al juego se desvían con la personalidad del chatbot.

El modelo tiene instrucciones de usar exclusivamente los hechos de las referencias.
Cuando no cita registros válidos del corpus, su respuesta se descarta y se pide
precisar la consulta. Los identificadores de fuentes se validan contra
las referencias recuperadas; no se aceptan enlaces inventados por el modelo.
Esto no comprueba por sí mismo la exactitud de cada afirmación. Los modelos pueden
equivocarse, incluso cuando citan fuentes válidas. No se garantiza conocer todo
Minecraft ni estar actualizado sin renovar sus datos.

Las peticiones de generación se envían exclusivamente a `127.0.0.1:11434` sin proxy.
El proyecto no descarga modelos durante una pregunta ni utiliza modelos cloud.
Si Ollama falla, se conserva el turno y se muestra el resultado del corpus con una
nota que explica la limitación. Las conversaciones nunca se publican en GitHub.

## Historial lateral

La barra izquierda se abre inicialmente y muestra los chats de tu espacio,
con búsqueda y selección de la conversación actual. La dirección conserva el chat
seleccionado. Un componente JavaScript local recuerda el espacio de este navegador
para volver a él al abrir la dirección principal. No usa bibliotecas externas.

Si borras los datos del navegador, cambias de navegador o de dirección/puerto,
puede perderse ese recordatorio. Conserva el enlace con `espacio` para recuperarlo.
Quien posea ese enlace puede acceder a ese espacio; no equivale a una cuenta con
contraseña. El contenido real se guarda en SQLite, dentro de `data/`, no en el
almacenamiento del navegador. En servidores compartidos no se mezclan espacios.

## Documentación técnica

- https://docs.ollama.com/windows
- https://docs.ollama.com/api/chat
- https://ollama.com/library/qwen3

Las pruebas con dobles de prueba verifican rutas, fuentes, historial y recuperación
de errores; no sustituyen una evaluación de respuestas reales del modelo instalado.

## Comprobación real en este equipo

El 2 de diciembre de 2026 se probaron Ollama y `qwen3:4b-instruct` con las
referencias locales. «Qué es el Warden» respondió Deep Dark del Overworld,
ceguera, vibraciones y olfato (72 segundos). «Cómo evito que me detecte» conservó
el contexto y respondió sigilo, distancia y distracción con bolas de nieve
(56 segundos). Ambas devolvieron referencias oficiales existentes. La receta
de catalejo se resolvió directamente: una amatista y dos lingotes de cobre.

Son comprobaciones de esos casos, no una evaluación exhaustiva de exactitud.
Los modelos sin documentos habían inventado datos; por eso se exige respaldo.
El historial conserva conversaciones y datos enseñados; no reentrena los pesos
del modelo ni convierte automáticamente cada pregunta en conocimiento verificado.

La ampliación enciclopédica incorpora 6120 registros en total. Los recuentos de
biomas, propiedades técnicas identificadas y definiciones reconocidas se sirven
directamente sin generación. También se recuperan fragmentos de la Wiki cuando
un tema explícito y varias palabras de la pregunta coinciden con su texto. Las
respuestas indican la revisión y pueden describir versiones históricas.
