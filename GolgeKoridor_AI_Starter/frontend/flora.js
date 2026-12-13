// Flora records are examples, not a local inventory or planting advice.
let floraCatalog = null;
let floraPhotos = {};
let shadeTreeCatalog = null;
const floraPanel = document.getElementById('floraPanel');
const floraDialog = document.getElementById('floraDialog');

function decodeFloraText(value) {
  return String(value || '').replace(/&#(x[0-9a-f]+|[0-9]+);/gi, (whole, code) => {
    const n = code[0].toLowerCase() === 'x' ? parseInt(code.slice(1),16) : Number(code);
    return n > 0 && n <= 0x10ffff && !(n >= 0xd800 && n <= 0xdfff) ? String.fromCodePoint(n) : whole;
  }).replace(/&amp;/g,'&').replace(/&quot;/g,'"').replace(/&apos;/g,"'");
}
function floraPhoto(entry) {
  const name = entry.scientific_name?.trim().toLowerCase();
  const photo = name && floraPhotos[name];
  return photo && /^flora_photos\/[a-f0-9]{16}\.webp$/.test(photo.path)
    && photo.author && photo.license && /^https:\/\//.test(photo.source)
    && /^https:\/\/creativecommons\.org\//.test(photo.license_url) ? photo : null;
}
function floraElement(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text != null) element.textContent = text;
  return element;
}
function floraLink(url, text) {
  const link = floraElement('a','flora-record-link');
  link.href = url; link.target = '_blank'; link.rel = 'noopener noreferrer';
  link.append(document.createTextNode(text), icon('external-link'));
  return link;
}
function showFloraImage(container, entry, photo) {
  container.replaceChildren(icon('sprout'));
  if (!photo) return;
  const image = floraElement('img','flora-photo');
  image.alt = entry.scientific_name + ' – referans görseli';
  image.loading = 'lazy'; image.decoding = 'async';
  image.addEventListener('error', () => image.remove(), {once:true});
  image.src = '/assets/' + photo.path;
  container.append(image);
}
function openFloraDetail(entry, record, city, photo) {
  document.getElementById('floraDialogTitle').textContent = decodeFloraText(entry.name);
  const image = document.getElementById('floraDialogImage');
  showFloraImage(image,entry,photo);
  const body = document.getElementById('floraDialogBody');
  body.replaceChildren();
  const add = (label,value) => {
    const row=floraElement('p');
    row.append(floraElement('strong','',label + ': '), document.createTextNode(decodeFloraText(value)));
    body.append(row);
  };
  add('Bilimsel ad', entry.scientific_name || 'Tür düzeyi belirtilmedi');
  add('İl',city);
  add(entry.shade_candidate?'Ön değerlendirme':'Kayıt türü ve kapsamı',entry.status);
  if(entry.shade_candidate){add('Gölge potansiyeli',entry.reason);add('Koşullar',entry.conditions);add('Saha kontrolü',record.site_check);}
  body.append(floraElement('p','',decodeFloraText(record.scope)));
  if(photo){
    body.append(floraElement('p','flora-photo-credit','Referans görseli; bu ilde veya seçili alanda çekildiği anlamına gelmez. Boyutlandırılmış WebP.'));
    add('Görsel kredisi',photo.author);
    body.append(floraLink(photo.source,'Görselin kaynağı'),document.createTextNode(' · '),floraLink(photo.license_url,photo.license));
  } else {
    body.append(floraElement('p','flora-photo-credit',entry.scientific_name
      ? 'Doğrulanabilir lisanslı görsel henüz mevcut değil.'
      : 'Tür düzeyi belirtilmediği için yanlış fotoğraf eşleştirilmedi.'));
  }
  const recordRow=floraElement('p');
  recordRow.append(floraLink(entry.source || record.source, entry.shade_candidate?'Tür özellikleri (RHS)':'Orijinal kayıt' + (entry.license ? ' (' + entry.license + ')' : '')));
  if(entry.shade_candidate){
    recordRow.append(document.createTextNode(' · '),floraLink(entry.range_source,'Yayılış (Kew)'),document.createTextNode(' · '),floraLink(entry.extra_source,'Ek tür kaynağı'));
  }
  body.append(recordRow);
  body.append(floraElement('p','flora-photo-credit',entry.shade_candidate?'Bu aday uzman incelemesi olmadan dikim kararı olarak kullanılamaz.':'Liste dikim tavsiyesi değildir.'));
  if (!floraDialog.open) floraDialog.showModal();
}
function renderShadeTree(code, city) {
  const panel=document.getElementById('shadeTreePanel');
  const container=document.getElementById('shadeTreeCard');
  container.replaceChildren();
  const key=shadeTreeCatalog?.provinces?.[code];
  const profile=key && shadeTreeCatalog.profiles?.[key];
  panel.hidden=!profile;
  if(!profile)return;
  const entry={...profile,shade_candidate:true};
  const record={scope:shadeTreeCatalog.scope,site_check:shadeTreeCatalog.site_check};
  const photo=floraPhoto(entry);
  const row=floraElement('article','flora-card shade-tree-card');
  const thumb=floraElement('button','flora-thumb');
  thumb.type='button';thumb.setAttribute('aria-label',entry.name+' ayrıntıları');
  showFloraImage(thumb,entry,photo);
  const content=floraElement('div','flora-card-copy');
  const title=floraElement('button','flora-name',entry.name);
  title.type='button';
  const detail=()=>openFloraDetail(entry,record,city,photo);
  thumb.addEventListener('click',detail);title.addEventListener('click',detail);
  content.append(title,floraElement('i','flora-scientific',entry.scientific_name),
    floraElement('span','flora-badge',entry.status),
    floraElement('p','shade-tree-reason',entry.reason));
  const more=floraElement('button','shade-tree-detail','Koşulları incele');
  more.type='button';more.addEventListener('click',detail);
  content.append(more);
  row.append(thumb,content);container.append(row);
}
function renderFlora(code, name) {
  floraPanel.hidden = !code;
  if(floraDialog.open) floraDialog.close();
  const list = document.getElementById('floraList');
  const source = document.getElementById('floraSource');
  list.replaceChildren();
  source.hidden=true;
  renderShadeTree(code,name);
  if (!code) return;
  document.getElementById('floraTitle').textContent = name + ' – Flora kayıtları';
  const record = floraCatalog?.provinces?.[code];
  const entries = record?.entries || [];
  document.getElementById('floraScope').textContent = decodeFloraText(record?.scope);
  document.getElementById('floraNote').textContent = entries.length
    ? entries.length + ' örnek kayıt · Liste dikim tavsiyesi değildir. Yerli/doğal yayılış ve tür düzeyi doğrulaması kaynağa bağlıdır.'
    : 'Bu il için kaynakları doğrulanmış yerel flora listesi henüz hazırlanmadı.';
  for (const entry of entries) {
    const photo=floraPhoto(entry);
    const row=floraElement('article','flora-card');
    const thumb=floraElement('button','flora-thumb');
    thumb.type='button';thumb.setAttribute('aria-label',decodeFloraText(entry.name)+' ayrıntıları');
    showFloraImage(thumb,entry,photo);
    const content=floraElement('div','flora-card-copy');
    const title=floraElement('button','flora-name',decodeFloraText(entry.name));
    title.type='button';
    const detail=()=>openFloraDetail(entry,record,name,photo);
    thumb.addEventListener('click',detail);title.addEventListener('click',detail);
    content.append(title);
    if(entry.scientific_name && entry.name.trim().toLowerCase()!==entry.scientific_name.trim().toLowerCase())
      content.append(floraElement('i','flora-scientific',entry.scientific_name));
    else if(entry.scientific_name)title.style.fontStyle='italic';
    content.append(floraElement('span','flora-badge',entry.scientific_name
      ? (photo?'Referans görseli · ':'')+decodeFloraText(entry.status)
      : 'Tür düzeyi belirtilmedi · '+decodeFloraText(entry.status)));
    content.append(floraLink(entry.source || record.source, 'Kaydı aç'+(entry.license?' ('+entry.license+')':'')));
    row.append(thumb,content);list.append(row);
  }
  source.hidden = !entries.length;
  if (entries.length) {
    source.href = record.source;
    source.replaceChildren(icon('external-link'),document.createTextNode(entries.some(entry=>entry.source)?'GBIF kayıtları':'İl kaynağı'));
  }
}
window.addEventListener('provincechange', e => renderFlora(e.detail.code, e.detail.name));
function refreshSelectedFlora() {
  const selected = document.getElementById('cityList');
  if (selected.value) renderFlora(selected.value,selected.selectedOptions[0].textContent);
}
fetch('/assets/flora_catalog.json').then(r => {
  if (!r.ok) throw new Error('HTTP '+r.status);
  return r.json();
}).then(data => {floraCatalog=data;refreshSelectedFlora();}).catch(()=>{floraCatalog=null;refreshSelectedFlora();});
fetch('/assets/flora_photos.json').then(r => {
  if (!r.ok) throw new Error('HTTP '+r.status);
  return r.json();
}).then(data => {floraPhotos=data.photos || {};refreshSelectedFlora();}).catch(()=>{floraPhotos={};});
fetch('/assets/shade_trees.json').then(r => {
  if (!r.ok) throw new Error('HTTP '+r.status);
  return r.json();
}).then(data => {shadeTreeCatalog=data;refreshSelectedFlora();}).catch(()=>{shadeTreeCatalog=null;});
