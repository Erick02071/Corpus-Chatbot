// Prueba el componente sin navegador ni conexiones de red.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const html = fs.readFileSync('componentes/espacio/index.html', 'utf8');
const script = html.match(/<script>([\s\S]*?)<\/script>/)[1];
const datos = new Map();
function ejecutar(espacio, bloqueado = false) {
  const mensajes = [];
  let recibir;
  const parent = {postMessage: m => mensajes.push(m)};
  vm.runInNewContext(script, {
    parent, crypto: {randomUUID: () => '11111111-1111-4111-a111-111111111111'},
    localStorage: {getItem: k => datos.get(k), setItem: (k, v) => {if (bloqueado) throw Error(); datos.set(k, v);}},
    addEventListener: (_, callback) => {recibir = callback;}
  });
  recibir({source: parent, data: {type: 'streamlit:render', args: {espacio}}});
  return mensajes.find(m => m.type === 'streamlit:setComponentValue').value;
}
assert.equal(ejecutar('a'.repeat(32)).espacio, 'a'.repeat(32));
assert.equal(ejecutar('').espacio, 'a'.repeat(32));
assert.equal(ejecutar('b'.repeat(32)).espacio, 'b'.repeat(32));
assert.equal(ejecutar('').espacio, 'b'.repeat(32));
assert.equal(ejecutar('', true).persistente, false);
console.log('Persistencia del navegador: 5 comprobaciones correctas.');
