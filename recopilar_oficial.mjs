import fs from 'node:fs';
fs.mkdirSync('data/guias_oficiales',{recursive:true});
const temas=['how-minecraft','how-craft','exploring-minecraft','minecraft-mobs','health-minecraft','minecraft-dimensions','what-is-minecraft','minecraft-difficulty','how-survive-your-first-night-minecraft','make-your-houses-better','minecraft-enchantments','minecraft-biomes','minecraft-inventory','minecraft-controls','minecraft-food','minecraft-mining'];
const resultados=[];
for(const tema of temas){
  const url='https://www.minecraft.net/es-es/article/'+tema;
  try{
    const r=await fetch(url,{headers:{'User-Agent':'CorpusMinecraftEducativo/3.0'},signal:AbortSignal.timeout(30000)});
    if(r.ok){fs.writeFileSync('data/guias_oficiales/'+tema+'.html',await r.text());resultados.push({tema,url});}
    else console.log(tema,r.status);
  }catch(e){console.log(tema,e.message);}
  await new Promise(r=>setTimeout(r,600));
}
fs.writeFileSync('data/guias_oficiales/indice.json',JSON.stringify(resultados,null,2));
console.log('Guías oficiales descargadas:',resultados.length);
