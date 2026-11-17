# Preparación del corpus en español

corpus_espanol.csv contiene las traducciones de las 353 preguntas aprobadas y
palabras clave redactadas en español según el significado de cada frase.
Se conservan título original, intención, autor, enlace y licencia disponible.

Las traducciones están redactadas y revisadas lingüísticamente por el asistente.
El vocabulario utiliza términos habituales en español y nombres de Minecraft.
Las afirmaciones de los usuarios y sus referencias a versiones se conservan como
consultas históricas. La verificación de las mecánicas y las respuestas se realizará
en la siguiente etapa. Los títulos vagos conservan una observación para precisar
su significado a partir del cuerpo. Un título se tradujo con ayuda del cuerpo ya
descargado porque su redacción original era poco clara; se identifica en observaciones_es.

## Campos agregados

- id_frase identifica de forma única la traducción de cada pregunta.
- utterance_es contiene su traducción y palabras_clave_es sus términos en español.
- idioma_es y origen_frase registran idioma y procedencia de la frase preparada.
- id_frase_base vincula la traducción con la pregunta original.
- estado_revision_es distingue traduccion_revisada y requiere_contexto.
- observaciones_es registra dudas de contexto, edición, alcance o formulación.
- version_minecraft conserva las versiones explícitas del título. Un valor vacío
  significa que no se encontró una versión en ese título. No se asigna una versión
  actual por defecto.
- duplicado_es_de identifica traducciones idénticas al normalizar puntuación,
  mayúsculas y tildes. También habrá que agrupar paráfrasis al preparar la evaluación.
- id_respuesta queda vacío hasta disponer de respuestas verificadas.

Cada registro procede de una pregunta real del foro. Las traducciones tienen
origen_frase igual a traduccion. Las variantes lingüísticas adicionales se
prepararán en otra etapa y se identificarán como variante_manual.

Para regenerar el CSV, ejecutar python preparar_espanol.py. El archivo
traducciones_fuente.json vincula títulos y traducciones con los identificadores
del foro y conserva la firma del corpus de entrada. Si el corpus aprobado cambia,
el script pide revisar esa correspondencia antes de regenerar.

El siguiente paso es resolver las observaciones de contexto, confirmar qué preguntas
se conservarán y preparar respuestas específicas con fuentes y versión aplicable.
