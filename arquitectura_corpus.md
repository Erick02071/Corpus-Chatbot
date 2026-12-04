# Arquitectura del corpus del chatbot de Minecraft

> **Documento de diseño inicial conservado como antecedente.** Los apartados que hablan de campos previstos, respuestas pendientes o alcance inicial describen una etapa anterior. Para mostrar el estado actual utiliza [la guía de exposición](presentacion/guia_corpus.html) y el [inventario calculado](presentacion/inventario_corpus.json). No interpretes los recuentos históricos de este documento como el total de la base activa.

## 1. Propósito y alcance

El chatbot ayudará a jugadores principiantes a consultar dudas de supervivencia en
Minecraft Java Edition. El usuario podrá escribir una pregunta en español y recibir
una explicación breve, clara y organizada en pasos cuando la consulta lo requiera.
La versión inicial cubrirá minería, fabricación, exploración, alimentación, combate,
Nether, encantamientos, aldeanos y granjas básicas.

Quedan fuera del alcance inicial los mods, la administración de servidores, los
comandos, los problemas de instalación o rendimiento y las mecánicas exclusivas de
otras ediciones. Cuando una respuesta dependa de la versión, el bot pedirá ese dato
y lo tendrá en cuenta antes de responder.

## 2. Tópico e intenciones

El tópico general del corpus será `Minecraft Java Edition / Supervivencia`.
Una intención representa lo que el usuario quiere conseguir con su pregunta.
Cada frase admitida tendrá una intención principal. Estos ejemplos son creados
para explicar el diseño y no se presentan como frases extraídas del foro.

| Intención | Consultas que comprende | Ejemplo ilustrativo |
|---|---|---|
| `buscar_diamantes` | Localizar y extraer diamantes | ¿Dónde puedo encontrar diamantes? |
| `hacer_portal_nether` | Construir o activar un portal al Nether | ¿Cómo hago un portal al Nether? |
| `comerciar_aldeanos` | Intercambios, profesiones y ofertas de aldeanos | ¿Cómo consigo un aldeano bibliotecario? |
| `sobrevivir_nether` | Prepararse y afrontar peligros del Nether | ¿Qué equipo necesito para entrar al Nether? |
| `encantar_equipo` | Encantar, reparar y combinar herramientas o armaduras | ¿Cómo reparo mi pico encantado? |
| `conseguir_comida` | Obtener, preparar o consumir alimentos y recuperar hambre | ¿Cómo consigo comida al empezar? |
| `minar_recursos` | Buscar y extraer minerales distintos del diamante | ¿Qué necesito para minar hierro? |
| `fabricar_construir` | Recetas, refugios y mecanismos básicos | ¿Cómo fabrico un horno? |
| `explorar_mundo` | Orientación, biomas, estructuras y dimensiones | ¿Cómo encuentro una aldea? |
| `sobrevivir_combates` | Protegerse, combatir y comprender el daño | ¿Cómo me protejo de los creepers? |
| `gestionar_granjas` | Organizar cultivos, criar animales y producir recursos | ¿Cómo construyo una granja de trigo? |

### Criterios para distinguir intenciones

Se clasificará según la acción solicitada y el contexto completo de la pregunta.
Las palabras clave servirán de apoyo a la anotación.

- Localizar diamantes corresponde a `buscar_diamantes`. Elegir un encantamiento
  para un pico de diamante corresponde a `encantar_equipo`.
- Construir un portal corresponde a `hacer_portal_nether`. Evitar peligros dentro
  del Nether corresponde a `sobrevivir_nether`.
- Conseguir alimento para comer corresponde a `conseguir_comida`. Diseñar una
  producción de cultivos o animales corresponde a `gestionar_granjas`.
- Encontrar una aldea corresponde a `explorar_mundo`. Cambiar profesiones o
  conseguir ofertas corresponde a `comerciar_aldeanos`.
- Si una pregunta contiene dos peticiones independientes o resulta ambigua, se
  marcará para revisión antes de incluirla en el corpus aprobado.

## 3. Personalidad y comportamiento

El chatbot tendrá la personalidad de un compañero de juego paciente y práctico.
Responderá en español con un tono cercano y respetuoso. Usará términos habituales
de Minecraft y explicará los que puedan resultar desconocidos para un principiante.

Las respuestas darán primero la información necesaria para resolver la consulta.
Cuando corresponda, incluirán materiales y pasos breves. La presentación será sobria,
sin stickers ni emojis. Se evitarán burlas, respuestas condescendientes y jerga
innecesaria.

Si faltan datos, pedirá una aclaración concreta. Si la consulta se sale del alcance,
explicará qué temas cubre y ayudará al usuario a reformularla. Si no existe una
respuesta revisada adecuada, indicará que necesita más información.

Ejemplo de aclaración redactado para el diseño:

> ¿Quieres construir el portal o necesitas ayuda para sobrevivir dentro del Nether?

La personalidad guiará la redacción de respuestas y los mensajes de interacción.

## 4. Unidad de información y origen

La unidad básica será una frase de consulta, o *utterance*, vinculada a una intención.
En la recolección actual, cada frase es el título de una pregunta de Arqade. El cuerpo
de las publicaciones y sus respuestas quedan pendientes de una posible recolección
posterior.

La extracción inicial mediante la API de Stack Exchange fue una exploración del
tema previa a este documento. Produjo 5,000 títulos únicos de Minecraft Java Edition.
Las reglas automáticas seleccionaron 819 y les asignaron una de las 11 intenciones.
Estas asignaciones son preliminares y requieren revisión humana. Por ejemplo, un
título sobre código interno del daño por caída fue incluido por contener `damage`.
Ese tipo de caso deberá revisarse conforme al alcance definido aquí.

Fuentes del proyecto:

- Foro: https://gaming.stackexchange.com/questions/tagged/minecraft-java-edition
- API: https://api.stackexchange.com/docs/questions

## 5. Estructura actual de los datos

Se utiliza CSV con codificación UTF-8 con BOM. Cada fila representa un título.
Las palabras clave se separan con ` | ` dentro de su celda.

| Campo | Tipo | Descripción |
|---|---|---|
| `topico` | Texto | Tema general al que pertenece la consulta |
| `intencion` | Categoría | Una de las 11 intenciones. Está vacía en la colección original |
| `utterance` | Texto | Título original de la publicación, con entidades HTML decodificadas y espacios normalizados |
| `palabras_clave` | Texto | Términos identificados por las reglas. Está vacío en la colección original |
| `idioma` | Código | `en` para las frases originales en inglés |
| `url` | URL | Enlace a la pregunta de origen |
| `id_pregunta` | Entero | Identificador de la pregunta en Arqade |
| `autor` | Texto | Nombre público del autor devuelto por la API |
| `url_autor` | URL o vacío | Enlace al perfil cuando esté disponible |
| `licencia` | Texto o vacío | Licencia informada por la API. Un valor vacío queda pendiente de verificar |

## 6. Campos previstos para la preparación del chatbot

Los siguientes campos se proponen para la siguiente etapa. Todavía deben agregarse
al corpus de trabajo durante la revisión y traducción.

| Campo | Uso previsto |
|---|---|
| `id_frase` | Identificador único de cada frase y variante |
| `utterance_es` | Traducción al español de la frase original |
| `origen_frase` | `traduccion` o `variante_manual` para registrar cómo se creó la frase en español |
| `id_frase_base` | Frase de la cual procede una variante |
| `estado_revision` | `pendiente`, `aprobado` o `descartado` |
| `observaciones` | Justificación de correcciones, dudas o descarte |
| `version_minecraft` | Versión mencionada en la consulta o pendiente de aclaración |
| `id_respuesta` | Referencia a una respuesta revisada cuando exista |

Las respuestas se organizarán en un archivo independiente con `id_respuesta`,
`intencion`, `consulta_cubierta`, `respuesta_es`, `fuentes`, `version_minecraft`
y `estado_revision`. Una intención podrá tener varias respuestas para atender
preguntas concretas diferentes. La selección de una respuesta deberá considerar
qué pregunta cubre y la versión aplicable.

## 7. Variedad lingüística y anotación

Se conservará el título original para rastrear cada traducción hasta su publicación.
Las variantes redactadas por el equipo quedarán identificadas y vinculadas a su
frase base. Se buscará variedad de vocabulario, longitud, tono y formas de pedir
ayuda, conservando el significado y la intención.

Ejemplo ilustrativo para `hacer_portal_nether`:

- ¿Cómo construyo un portal al Nether?
- Quiero ir al Nether, ¿cómo hago el portal?
- ¿Qué necesito para crear el portal del Nether?

La revisión comprobará que cada frase es comprensible, pertenece al alcance y tiene
la intención adecuada. También corregirá palabras clave y duplicados. Las preguntas
fuera del alcance se marcarán como descartadas en el archivo de trabajo para
conservar la decisión de revisión.

La cantidad final de frases aprobadas dependerá de esta revisión. Las 5,000 frases
recolectadas y las 819 clasificadas automáticamente describen etapas diferentes del
proyecto. No se ha establecido una cantidad definitiva por intención.

## 8. Organización y validación posterior

Los archivos actuales son `preguntas_arqade.csv`, `corpus_anotado.csv`,
`recolectar.py`, `README.md` y este documento. El corpus revisado y el archivo de
respuestas se crearán en etapas posteriores.

Para evaluar el futuro chatbot se reservarán preguntas aprobadas que no se utilicen
para entrenarlo. Las traducciones y variantes de una misma pregunta de origen
permanecerán en el mismo grupo de entrenamiento o evaluación para evitar que una
reformulación casi idéntica aparezca en ambos. Se comprobarán el reconocimiento de
intenciones, la pertinencia de las respuestas y las solicitudes de aclaración.

La lógica y el corpus se prepararán antes de desarrollar la interfaz en Streamlit.
El proyecto se publicará en GitHub con instrucciones de ejecución y los datos de
atribución de las fuentes.
