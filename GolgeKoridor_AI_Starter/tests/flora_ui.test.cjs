const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

test('province changes show sourced flora and clear unsupported selections', async () => {
  const catalog = JSON.parse(fs.readFileSync(path.join(__dirname, '../frontend/flora_catalog.json'), 'utf8'));
  const shade = JSON.parse(fs.readFileSync(path.join(__dirname, '../frontend/shade_trees.json'), 'utf8'));
  const nodes = new Map();
  function node(id) {
    if (!nodes.has(id)) nodes.set(id, {
      hidden: false, textContent: '', href: '', value: '', selectedOptions: [], children: [],
      replaceChildren() { this.children = []; },
      append(...items) { this.children.push(...items); }, style:{}, setAttribute(){}, addEventListener(){}
    });
    return nodes.get(id);
  }
  let provinceChange;
  const context = {
    document: {getElementById: node, createElement: () => node(`item-${nodes.size}`),
      createTextNode: value => value},
    window: {addEventListener: (name, callback) => { if (name === 'provincechange') provinceChange = callback; }},
    icon: name => ({icon:name}),
    fetch: async url => ({ok: true, json: async () => url.includes('flora_photos') ? {photos:{}} : url.includes('shade_trees') ? shade : catalog})
  };
  vm.createContext(context);
  vm.runInContext(fs.readFileSync(path.join(__dirname, '../frontend/flora.js'), 'utf8'), context);
  await new Promise(resolve => setImmediate(resolve));

  for (const code of ['TR-06', 'TR-35', 'TR-42', 'TR-78']) {
    provinceChange({detail: {code, name: code}});
    assert.equal(node('floraPanel').hidden, false);
    assert.equal(node('floraList').children.length, catalog.provinces[code].entries.length);
    assert.equal(node('floraSource').href, catalog.provinces[code].source);
    assert.match(node('floraNote').textContent, /dikim tavsiyesi değildir/);
  }
  assert.equal(Object.keys(catalog.provinces).length, 81);
  assert.equal(Object.keys(shade.provinces).length,81);
  for (let i = 1; i <= 81; i++) {
    const code = `TR-${String(i).padStart(2, '0')}`;
    const record = catalog.provinces[code];
    assert.ok(record && record.entries.length, `${code} flora record`);
    provinceChange({detail: {code, name: code}});
    assert.equal(node('floraList').children.length, record.entries.length);
    assert.equal(node('shadeTreePanel').hidden,false);
    assert.equal(node('shadeTreeCard').children.length,1);
    const candidate=shade.profiles[shade.provinces[code]];
    assert.ok(candidate.scientific_name && candidate.conditions && candidate.reason);
    assert.match(candidate.source,/^https:\/\/www\.rhs\.org\.uk\//);
    assert.equal(node('floraSource').href, record.source);
    for (const entry of record.entries) {
      if (entry.source) {
        assert.match(entry.source, /^https:\/\/www\.gbif\.org\/occurrence\/\d+$/);
        assert.ok(entry.license);
      }
    }
  }
  provinceChange({detail: {code: ''}});
  assert.equal(node('floraPanel').hidden, true);
  assert.equal(node('shadeTreePanel').hidden,true);
  assert.equal(node('shadeTreeCard').children.length,0);
});

test('flora labels decode escaped characters and photos require a valid local manifest', async () => {
  const context = {
    document:{getElementById:()=>({}),createTextNode:x=>x},
    window:{addEventListener(){}},
    fetch:async()=>({ok:true,json:async()=>({photos:{}})})
  };
  vm.createContext(context);
  vm.runInContext(fs.readFileSync(path.join(__dirname,'../frontend/flora.js'),'utf8'),context);
  assert.equal(context.decodeFloraText('Eski&#351;ehir'),'Eskişehir');
  assert.equal(context.floraPhoto({scientific_name:null}),null);
  vm.runInContext("floraPhotos = {'lamium orientale': {path:'flora_photos/0123456789abcdef.webp',author:'Test author',license:'CC BY 4.0',license_url:'https://creativecommons.org/licenses/by/4.0/',source:'https://example.org/photo'}}",context);
  assert.equal(context.floraPhoto({scientific_name:'Lamium orientale'}).author,'Test author');
  assert.equal(context.floraPhoto({scientific_name:'Caragana grandiflora'}),null);
  vm.runInContext("floraPhotos['lamium orientale'].path='https://example.org/a.jpg'",context);
  assert.equal(context.floraPhoto({scientific_name:'Lamium orientale'}),null);
});
