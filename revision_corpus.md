# Revisión inicial de los títulos

Se revisaron los 819 títulos conforme al alcance de arquitectura_corpus.md.
Las decisiones se registran en decisiones_revision.json y se reproducen con
`python revisar_corpus.py`.

corpus_revisado.csv contiene todos los registros, su intención original, intención
revisada, estado y observación. corpus_aprobado.csv contiene los títulos admitidos.

- **Aprobado** indica pertenencia al alcance según el título y una intención revisada.
  La respuesta, la versión y la traducción siguen pendientes.
- **Descartado** identifica consultas fuera del alcance, automatizaciones avanzadas
  o títulos duplicados tras normalizar mayúsculas y puntuación.
- **Pendiente** requiere consultar el cuerpo de la publicación para resolver dudas
  sobre el alcance o significado. Estos registros se conservan para continuar su revisión.

La revisión se basa en títulos. Los cuerpos y las respuestas aún deben consultarse
para resolver los casos pendientes. Las palabras clave conservan las coincidencias
del recolector y deben revisarse al preparar las frases en español.

## Segunda revisión con contexto

Se descargaron los cuerpos de las 217 publicaciones pendientes mediante la API
oficial. Se conservan con sus metadatos en contexto_pendientes.json.
Las decisiones basadas en título y cuerpo están en decisiones_contexto.json.
Se admitieron 49 consultas adicionales y se descartaron 168.

El resultado acumulado es de **353 títulos aprobados y 466 descartados** sobre los
819 revisados, con **99 correcciones de intención**. Esta fase de clasificación
quedó resuelta. Las respuestas, traducciones y palabras clave finales siguen pendientes.
Los 304 títulos admitidos en la primera revisión conservan su método de revisión
por título. Los 217 revisados en esta segunda fase indican revisión por título y cuerpo.

Las decisiones sobre complejidad son editoriales y siguen el alcance inicial.
Se excluyeron circuitos avanzados y granjas especializadas, manteniendo consultas
básicas de cultivo, mecanismos y supervivencia. Los registros descartados se
conservan para que estas decisiones puedan modificarse.

Para reproducir la segunda revisión, ejecutar primero consultar_pendientes.py
(solo si falta el contexto descargado), después revisar_contexto.py y finalmente
revisar_corpus.py. Este último incorpora las decisiones contextualizadas al CSV.

Se corrigieron, entre otras, preguntas sobre encantamientos de herramientas de
diamante, cultivos y cría, distribución de esmeraldas y comportamiento de gólems.
Las intenciones se asignaron según lo solicitado en cada pregunta.

resumen_revision.json contiene los recuentos actualizados. La distribución por
intención es desigual. Antes del entrenamiento habrá que revisar los pendientes
y decidir qué clases necesitan más ejemplos.
