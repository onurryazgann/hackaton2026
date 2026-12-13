// Static, sourced flora names. A reported name is not a species-level
// distribution record or a recommendation to plant it at the selected site.
let floraCatalog = null;
const floraPanel = document.getElementById('floraPanel');
function renderFlora(code, name) {
  floraPanel.hidden = !code;
  if (!code) return;
  document.getElementById('floraTitle').textContent = `${name} – Flora kayıtları`;
  const list = document.getElementById('floraList');
  list.replaceChildren();
  const record = floraCatalog?.provinces?.[code];
  const entries = record?.entries || [];
  document.getElementById('floraNote').textContent = entries.length
    ? `${record.scope} Liste dikim tavsiyesi değildir; bilimsel adı boş bırakılan adlar tür düzeyinde doğrulanmadı.`
    : 'Bu il için kaynakları doğrulanmış yerel flora listesi henüz hazırlanmadı.';
  for (const entry of entries) {
    const row = document.createElement('p');
    const title = document.createElement('strong');
    title.textContent = entry.name;
    row.append(title, document.createTextNode(` · ${entry.scientific_name || entry.group} · ${entry.status}`));
    if (entry.source) {
      const link = document.createElement('a');
      link.href = entry.source;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      link.textContent = ` | Kaydı aç (${entry.license || 'kaynak'})`;
      row.append(link);
    }
    list.append(row);
  }
  const source = document.getElementById('floraSource');
  source.hidden = !entries.length;
  if (entries.length) {
    source.href = record.source;
    source.textContent = entries.some(entry => entry.source) ? 'GBIF kayıtları' : 'İl kaynağı';
  }
}
window.addEventListener('provincechange', e => renderFlora(e.detail.code, e.detail.name));
fetch('/assets/flora_catalog.json').then(r => {
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  return r.json();
}).then(data => {
  floraCatalog = data;
  const selected = document.getElementById('cityList');
  if (selected.value) renderFlora(selected.value, selected.selectedOptions[0].textContent);
}).catch(() => {
  floraCatalog = null;
  const selected = document.getElementById('cityList');
  if (selected.value) renderFlora(selected.value, selected.selectedOptions[0].textContent);
});
