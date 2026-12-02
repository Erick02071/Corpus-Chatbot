# Vocabulario de criaturas

`entities.json` procede de [PrismarineJS/minecraft-data](https://github.com/PrismarineJS/minecraft-data),
ruta `data/pc/1.20.5/entities.json`. Se utiliza para reconocer nombres e identificadores,
no para afirmar que las mecánicas de esa versión siguen vigentes en todas las demás.

El proyecto declara licencia MIT en su [README](https://github.com/PrismarineJS/minecraft-data#license)
y advierte que algunas fuentes de datos pueden tener condiciones propias.
Créditos: colaboradores de PrismarineJS/minecraft-data.

El reconocimiento se complementa con los nombres del catálogo local de imágenes
y alias revisados en español en `juego.py`. Los iconos conservan sus créditos
independientes en `assets/minecraft/CREDITOS.md`.

Las recetas por familias son tablas explícitas en `juego.py`, con fuentes enlazadas
por objeto y reglas separadas para netherita antes y después de Java 1.20.
`items.json` y `recipes.json` proceden de `minecraft-data@3.117.0`, rutas
`data/pc/1.21.1/`, publicadas por PrismarineJS/minecraft-data (MIT). Se extrajeron
como datos sin ejecutar scripts del paquete. Hay 1333 objetos y 1470 variantes
de receta; el motor ofrece una variante por producto (782 productos).
`FORMATO_RECETAS.md` conserva la documentación del formato del mismo proyecto.

`nombres.json` contiene únicamente 1435 nombres de objetos y entidades de los
recursos oficiales Java 1.21.1 (inglés del catálogo, español de México y España).
`origen_idiomas.json` documenta URLs y hashes de los recursos de Mojang. Los nombres
y recursos de Mojang no reciben la licencia MIT de PrismarineJS. Las traducciones
completas usadas para extraer esos nombres permanecen en `data/` y no se publican.

Estas versiones son referencias concretas. No se afirma cubrir todos los objetos,
recetas o versiones actuales de Minecraft.
