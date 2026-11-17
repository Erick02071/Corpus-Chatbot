# Resolución del contexto y base de respuestas

Se consultaron los cuerpos de las 353 preguntas aprobadas y se guardaron 562
respuestas de la comunidad. De esas preguntas, 165 tenían respuesta aceptada.
Las fuentes están en fuentes_preguntas.json, fuentes_respuestas.json y
fuentes_todas_respuestas.json. La selección inicial prefiere la respuesta aceptada
y después la más votada; sirve como candidata para revisión.

## Resolución de las 26 observaciones

Se precisaron 17 consultas utilizando sus cuerpos. Otras nueve se excluyeron por
automatización avanzada, mods, estadísticas especializadas, fallo de una snapshot
o edición indeterminada. Las razones están en resoluciones_observaciones.json y
exclusiones_contexto_espanol.csv. Se conservaron los archivos anteriores como
instantáneas del proceso.

corpus_espanol_preparado.csv contiene 344 consultas conservadas, su traducción
original y el campo consulta_es, que incorpora aclaraciones del contexto cuando
corresponde. Cada consulta se vincula con respuestas.csv mediante id_respuesta.

## Estado de las respuestas

Se redactaron textos en español para las **344 consultas conservadas**.
Hay **225 respuestas informativas y 119 aclaraciones**. Todas las filas tienen
texto y están vinculadas con su consulta mediante id_respuesta.

Las 327 respuestas que faltaban se registran por identificador de pregunta en
respuestas_redactadas.txt. preparar_respuestas.py las integra con las 17 decisiones
contextuales previas. Las informativas de esta tanda resumen el caso documentado;
las aclaraciones identifican datos faltantes, fuentes débiles, diferencias de
edición, comandos fuera del alcance o contradicciones de las respuestas del foro.

Las fuentes aceptadas también pueden estar desactualizadas. Se contrastó el caso
de los sacos con las notas oficiales de Java 1.21.2. En otros casos se detectaron
limitaciones de versiones antiguas de portales, confusión entre chunks cargados
y funcionamiento de granjas, o respuestas sobre puertas sin una versión clara.
Estos casos piden aclaraciones y conservan observaciones.

Una respuesta revisada en una fuente histórica debe contrastarse para la versión
objetivo antes de usarla como una instrucción general. Los borradores y las filas
con vigencia pendiente todavía requieren contraste de compatibilidad. La consulta sobre dormir cerca de monstruos
conserva estado de borrador porque se sintetizaron recomendaciones que requieren
verificar las condiciones concretas de la cama y el alcance de los monstruos.

respuestas.csv conserva el enlace, autor, perfil, licencia disponible, puntuación
y marca de aceptación de la respuesta seleccionada. Una licencia vacía se mantiene
como dato pendiente; la atribución debe conservarse al publicar el proyecto.

Para reproducir los archivos, ejecutar python preparar_respuestas.py después de
preparar_espanol.py. Las decisiones se aplican a los 26 registros señalados del
corpus original traducido. El script no reescribe esos archivos de entrada.

El trabajo siguiente es leer y contrastar las fuentes candidatas de las consultas
informativas para una versión objetivo, resolver el borrador identificado y
preparar la selección de respuestas. La redacción inicial quedó completa; la
vigencia para cualquier versión actual no queda garantizada por la puntuación
de una fuente. El campo verificacion_vigencia registra esa distinción.

## Uso en el chatbot

Una respuesta informativa pertenece a la consulta concreta de su fila. Compartir
una intención no basta para intercambiar respuestas: buscar hierro y preguntar
por cuero pueden estar en la misma categoría pero necesitan información distinta.
La selección debe comparar el significado de la consulta y pedir contexto cuando
sea insuficiente. Las aclaraciones requieren un flujo de seguimiento, ya que pedir
la versión no termina por sí solo la ayuda al usuario.

Antes de entrenar, agrupar preguntas equivalentes y sus traducciones o variantes
para mantenerlas en la misma partición de evaluación. La ausencia de títulos
idénticos no garantiza que no existan paráfrasis del mismo problema.
