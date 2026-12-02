# Recorrido visual

`descenso.webp` es un paisaje generado con la herramienta integrada de generación
de imágenes y convertido a WebP para usarlo sin conexión. Ilustración inspirada
en Minecraft; no es una captura del juego ni un recurso oficial de Mojang.

Prompt de creación: paisaje panorámico vertical continuo de bloques, estilo voxel,
sin texto ni interfaz. De arriba abajo: pradera soleada, tierra y piedra, cuevas
profundas, Nether de lava y basalto, End con islas y pilares de obsidiana. Bordes
detallados y centro más tranquilo para los mensajes, transiciones naturales,
colores cinematográficos y geometría cúbica.

El fondo se desplaza con las preguntas del chat actual: 0 pradera, 5 subsuelo,
10 cuevas, 15 Nether y 20 End. Cada pregunta intermedia avanza un 5 %. Al llegar
al End permanece allí. Se recupera desde el historial y se reinicia con un chat
nuevo. Es un recorrido visual: el Nether y el End son dimensiones distintas,
no capas reales bajo el Overworld. No depende de conexiones externas.

El ritmo se puede ajustar en `paisaje.py`. Se respeta la preferencia del navegador
de reducir movimiento; en ese caso el cambio ocurre sin animación.
