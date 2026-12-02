// Recopilación pública y reproducible, con pausas, límites y atribución.
import fs from 'node:fs';
const base = 'https://es.minecraft.wiki/api.php';
const destino = 'data/wiki_es';
fs.mkdirSync(destino, {recursive: true});
const pausa = ms => new Promise(r => setTimeout(r, ms));
async function pedir(parametros) {
  const url = base + '?' + new URLSearchParams({format:'json',formatversion:'2',maxlag:'5',...parametros});
  for (let intento=0;intento<3;intento++) {
    const r = await fetch(url,{headers:{'User-Agent':'CorpusMinecraftEducativo/3.0 (offline student knowledge corpus)'},signal:AbortSignal.timeout(45000)});
    if (r.status === 429 || r.status === 503) { await pausa(10000); continue; }
    if (!r.ok) throw Error('HTTP '+r.status);
    const d = await r.json();
    if (d.error?.code === 'maxlag') { await pausa(5000); continue; }
    if (d.error) throw Error(JSON.stringify(d.error));
    await pausa(600);
    return d;
  }
  throw Error('Se agotaron los reintentos');
}
const derechos=await pedir({action:'query',meta:'siteinfo',siprop:'rightsinfo'});
fs.writeFileSync(destino+'/derechos.json',JSON.stringify(derechos,null,2));
let titulos=[],continuacion={};
do {
  const d=await pedir({action:'query',list:'allpages',apnamespace:'0',apfilterredir:'nonredirects',aplimit:'500',...continuacion});
  titulos.push(...d.query.allpages.map(p=>p.title));continuacion=d.continue||{};
} while(continuacion.apcontinue && titulos.length<15000);
fs.writeFileSync(destino+'/titulos.json',JSON.stringify(titulos));
const utiles=titulos.filter(t=>!/(?:Edition|Edición|Java |Bedrock |\d{2}w\d{2}|\d\.\d|\.png|\.ogg|\/|Minecraft Dungeons|Minecraft Legends|Minecraft Earth|Pre-release|Snapshot|Launcher|Lanzador)/i.test(t));
const semillas=['Bioma','Encantamiento','Poción','Alquimia','Redstone','Aldeano','Comercio','Agricultura','Cultivo','Comida','Hambre','Salud','Armadura','Daño','Criatura','Herramienta','Minería','Diamante','Netherita','Piedra','Hierro','Oro','Cobre','Lápislázuli','Esmeralda','Obsidiana','Madera','Construcción','Supervivencia','Exploración','Superficie','Nether','El End','Wither','Dragón del End','Warden','Breeze','Fortaleza','Bastión en ruinas','Aldea','Cámara de pruebas','Cueva','Océano','Desierto','Bosque','Llanura','Taiga','Jungla','Pantano','Jardín pálido','Montaña','Maza','Tridente','Élitros','Portal del Nether','Portal del End','Mesa de encantamientos','Soporte para pociones','Horno','Alto horno','Ahumador','Tolva','Pistón','Observador','Comparador de redstone','Repetidor de redstone','Bloque de comandos','Comandos','Pesca','Reproducción','Domesticación','Experiencia','Reparación','Irrompibilidad','Fortuna','Toque de seda','Eficiencia','Protección','Manzana dorada','Zanahoria dorada','Baliza','Faro','Esponja','Mapa','Brújula','Semilla','Generación del mundo'];
const elegidos=new Set(semillas.filter(t=>titulos.includes(t)));
// Muestra repartida a lo largo del alfabeto, además de los temas fundamentales.
for(let i=0;i<600;i++) if(utiles.length) elegidos.add(utiles[Math.floor(i*utiles.length/600)]);
const lista=[...elegidos];let paginas=[];
if(fs.existsSync(destino+'/paginas.json')) paginas=JSON.parse(fs.readFileSync(destino+'/paginas.json')).paginas;
const existentes=new Set(paginas.map(p=>p.title));
const pendientes=lista.filter(t=>!existentes.has(t));
let siguiente=0,terminadas=0;
async function descargar(){
while(siguiente<pendientes.length){
  const titulo=pendientes[siguiente++];
  const d=await pedir({action:'query',prop:'extracts|info|revisions',inprop:'url',rvprop:'ids|timestamp',explaintext:'1',exlimit:'1',exchars:'14000',redirects:'1',titles:titulo});
  paginas.push(...(d.query.pages||[]).filter(p=>p.extract&&!p.missing));
  fs.writeFileSync(destino+'/paginas.json',JSON.stringify({fecha:new Date().toISOString(),fuente:base,derechos:derechos.query.rightsinfo,paginas},null,2));
  terminadas++;
  if(terminadas%20===0) console.log(`${terminadas}/${pendientes.length}; ${paginas.length} artículos`);
}
}
await Promise.all([descargar(),descargar()]);
console.log('Artículos descargados:',paginas.length);
