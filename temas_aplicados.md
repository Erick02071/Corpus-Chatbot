# Temas aplicados al chatbot

Para la exposición del estado actual del corpus consulta [la guía de archivos y ejemplos](presentacion/guia_corpus.html). Este documento explica la relación técnica con la materia; no sustituye el temario o la rúbrica del profesor.

La correspondencia se basa en los ejercicios disponibles del proyecto y en las
conversaciones consultadas sobre corpus, intenciones e inferencia. La lista formal
del temario del profesor puede servir después para comprobar otros requisitos.

| Tema | Aplicación concreta | Dónde comprobarlo |
|---|---|---|
| Funciones y modularización | Separar normalización, reglas, memoria y presentación | normalizar, reglas_chat.py, memoria.py y app.py |
| Funciones puras | Convertir el mismo texto a los mismos tokens sin modificar la memoria | normalizar y texto_simple |
| Funciones lambda | Expresar predicados de alcance y condiciones de selección | respuesta_ajena y Chatbot._basico_aplicable |
| Funciones de orden superior | Filtrar registros utilizables y transformar consultas | filter y map en Chatbot.__init__ y separar_preguntas |
| Listas, tuplas, conjuntos y diccionarios | Corpus, reglas ordenadas, entidades y correspondencia de identificadores | self.filas, ENTIDADES, self.indices |
| Recursividad | Resolver por separado varias preguntas explícitas en un mensaje y reunir sus respuestas | Chatbot._responder y separar_preguntas |
| Lógica proposicional y predicados | Combinar tema, acción y exclusiones antes de entregar una respuesta básica | Reglas con and, or, not y operaciones de conjuntos en _basico_aplicable |
| Reglas de inferencia | Si coinciden las condiciones de una regla, seleccionar el conocimiento correspondiente | Reglas de portal, recursos, aldeanos y mesa de encantamientos |
| Árboles de decisión | Aprender un tópico a partir de características TF-IDF y usarlo en el desempate | DecisionTreeClassifier y self.arbol.predict |
| Procesamiento de texto | Normalización de tildes, tokenización, sinónimos, plurales y errores de escritura | normalizar |
| Corpus e intenciones | Vincular consultas con tópicos y respuestas específicas | corpus_espanol_preparado.csv y respuestas.csv |
| Recuperación de información | Comparar vectores de palabras y caracteres con productos sobre vectores normalizados | Matrices TF-IDF en _responder |
| Orientación a objetos | Encapsular el motor, la memoria y un resultado de conversación | Chatbot, Memoria y Resultado |
| Archivos y persistencia | Leer CSV y JSON, y conservar conversaciones mediante SQLite | Constructores y métodos de Memoria |
| Aprendizaje por retroalimentación | Guardar asociaciones útiles y retirarlas cuando el usuario las corrige | marcar_util, reforzar y retirar_expresion |

## Ejemplo de regla lógica

Para elegir la explicación básica de diamantes se comprueba que:

- La consulta contiene la entidad diamante.
- No se refiere a una espada, encantamiento, probabilidad u otro subproblema excluido.

Si ambas condiciones son verdaderas, se selecciona la síntesis de búsqueda de
diamantes. Si no se cumple la regla, el mensaje continúa por la recuperación del
corpus. La inferencia selecciona una respuesta documentada; su conclusión sigue
dependiendo de las condiciones y fuentes de esa respuesta.

## Papel del árbol aprendido

El árbol se entrena con las consultas y palabras clave de los registros del corpus
y las síntesis básicas, utilizando la intención como etiqueta. Su predicción aporta
un pequeño desempate entre candidatos que ya comparten entidades con la consulta.
La predicción por sí sola no habilita una respuesta ajena al tema.

explicar_modelo.py permite ver un extracto del árbol y el número de clases. El
entrenamiento sobre estos mismos registros no constituye una evaluación
independiente. La similitud y la predicción del tópico tampoco representan una
probabilidad de verdad de las respuestas.

## Recursión y caso base

Si un mensaje incluye dos preguntas delimitadas por signos de interrogación,
separar_preguntas lo divide y _responder se llama para cada parte. Cada llamada
recibe una sola pregunta y llega al caso base de respuesta individual. Finalmente,
el motor reúne los textos y elimina fuentes duplicadas. Un mensaje normal con
una sola pregunta no se divide.

## Memoria y aprendizaje

Cada turno se guarda en SQLite, separado por espacio de memoria. Los datos que el
usuario enseña se almacenan aparte y se muestran como enseñados por el usuario.
Las formas de preguntar confirmadas como útiles se asocian con un identificador
de respuesta del corpus. La corrección negativa retira la asociación aprendida.
El árbol sigue representando el corpus cargado; el aprendizaje personal se resuelve
mediante la memoria de conocimientos y expresiones.

## Flujo de una consulta

```mermaid
flowchart TD
    A[Mensaje] --> B[Normalización y contexto]
    B --> C{Regla de conversación o alcance}
    C -->|Saludo o tema ajeno| D[Respuesta con personalidad]
    C -->|Consulta de Minecraft| E[Memoria personal y reglas básicas]
    E -->|Hay conocimiento aplicable| H[Respuesta directa con procedencia]
    E -->|Hace falta recuperar| F[TF-IDF y árbol de tópico]
    F --> G{Respaldo suficiente}
    G -->|Sí| H
    G -->|No| I[Aclaración o límite del conocimiento]
    D --> J[Guardar turno en SQLite]
    H --> J
    I --> J
```
