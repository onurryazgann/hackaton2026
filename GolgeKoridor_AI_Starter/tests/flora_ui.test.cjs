const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

test('province changes show sourced flora and clear unsupported selections', async () => {
  const catalog = JSON.parse(fs.readFileSync(path.join(__dirname, '../frontend/flora_catalog.json'), 'utf8'));
  const nodes = new Map();
  function node(id) {
    if (!nodes.has(id)) nodes.set(id, {
      hidden: false, textContent: '', href: '', value: '', selectedOptions: [], children: [],
      replaceChildren() { this.children = []; },
      append(...items) { this.children.push(...items); }
    });
    return nodes.get(id);
  }
  let provinceChange;
  const context = {
    document: {getElementById: node, createElement: () => node(`item-${nodes.size}`),
      createTextNode: value => value},
    window: {addEventListener: (name, callback) => { if (name === 'provincechange') provinceChange = callback; }},
    fetch: async () => ({ok: true, json: async () => catalog})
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
  for (let i = 1; i <= 81; i++) {
    const code = `TR-${String(i).padStart(2, '0')}`;
    const record = catalog.provinces[code];
    assert.ok(record && record.entries.length, `${code} flora record`);
    provinceChange({detail: {code, name: code}});
    assert.equal(node('floraList').children.length, record.entries.length);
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
});
