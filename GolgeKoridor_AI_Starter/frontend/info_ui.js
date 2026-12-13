// Contextual methodology stays in the document and remains keyboard accessible.
function addInfo(target, label, contents) {
  if (!target) return;
  const heading = target.querySelector('h2, h3, h4');
  if (!heading) return;
  const row = document.createElement('div');
  row.className = 'info-heading';
  heading.before(row);
  row.append(heading);
  const holder = document.createElement('div');
  holder.className = 'info-holder';
  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'info-trigger';
  button.setAttribute('aria-label', label + ' hakkında bilgi');
  button.setAttribute('aria-expanded', 'false');
  button.setAttribute('aria-controls', 'info-' + target.id);
  button.append(icon('info'));
  const content = document.createElement('div');
  content.className = 'info-popover';
  content.id = 'info-' + target.id;
  content.setAttribute('role', 'group');
  content.setAttribute('aria-label', label + ' açıklaması');
  for (const item of contents) {
    if (typeof item === 'string') {
      const paragraph = document.createElement('p');
      paragraph.textContent = item;
      content.append(paragraph);
    } else if (item) content.append(item);
  }
  holder.append(button, content);
  row.append(holder);
  button.addEventListener('click', () => {
    const opening = !holder.classList.contains('is-open');
    document.querySelectorAll('.info-holder.is-open').forEach(closeInfo);
    holder.classList.toggle('is-open', opening);
    button.setAttribute('aria-expanded', String(opening));
  });
}
function closeInfo(holder) {
  holder.classList.remove('is-open');
  holder.querySelector('button').setAttribute('aria-expanded', 'false');
}
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape') return;
  const active = document.querySelector('.info-holder.is-open');
  if (active) {
    closeInfo(active);
    active.querySelector('button').focus();
  }
});
document.addEventListener('click', event => {
  if (!event.target.closest('.info-holder'))
    document.querySelectorAll('.info-holder.is-open').forEach(closeInfo);
});

const greeningMethod = document.querySelector('#greeningPanel > .source-note');
addInfo(document.getElementById('floraPanel'), 'Flora kayıtları', [
  'Kayıtlar il düzeyindedir. Tekil gözlemler yerel yetişme koşullarını, doğal yayılışı veya dikim uygunluğunu kanıtlamaz.',
  'Kayıtların kapsamı, doğrulama durumu ve kaynak bağlantıları listede gösterilir.',
  document.getElementById('floraScope')
]);
document.getElementById('floraScope').hidden = false;
addInfo(document.getElementById('greeningPanel'), 'Ağaçlandırma önceliği', [
  greeningMethod,
  'Puan, ağaç açığına %70 ve yapılaşma göstergesine %30 ağırlık veren, kalibre edilmemiş bir tarama göstergesidir. %30 referansı her bölgede kesin dikim hedefi değildir.'
]);
const greeningReason = document.createElement('p');
document.getElementById('info-greeningPanel').append(greeningReason);
addInfo(document.getElementById('roadPanel'), 'Yaya koridoru önceliği', [
  'Gerçek OSM yol eksenleri 10 m metrik tamponla taranır; %60 asgari geçerli alan aranır. Puan gölge veya yaya konforu ölçümü değildir.',
  'Yol ekseni kaldırım konumunu doğrulamaz. Haritadaki kesim ve kaynak atfı doğrudan görünür.'
]);
const planningMethod = document.querySelector('#planningPanel > .disclaimer');
addInfo(document.getElementById('planningPanel'), 'Yeşil altyapı senaryosu', [
  planningMethod,
  'İki strateji aynı müdahale adediyle karşılaştırılır; yağış ve akış katsayısı değiştirilebilir. Sonuçlar gerçekleşmiş etki veya mühendislik projesi değildir.'
]);
addInfo(document.querySelector('.results'), 'Arazi örtüsü sonuçları', [
  'Konarı pilotunda 2021 tarihli izinli ortofoto üzerinde yerel SegFormer çalışır. Pilot dışında ESA WorldCover 2021 sınıflaması 10 m çözünürlükte gösterilir; yerel AI modeli çalışmaz.',
  'Sınıf yüzdeleri seçili geçerli piksellerin dağılımıdır. Görüntü tarihi, lisans, çözünürlük ve kritik sınırlar sonuç altında görünür.'
]);

const legend = document.getElementById('legend');
const legendSection = document.createElement('section');
legendSection.id = 'legendSection';
legendSection.className = 'legend-section';
const legendTitle = document.createElement('h3');
legendTitle.textContent = 'Arazi örtüsü lejantı';
legend.before(legendSection);
legendSection.append(legendTitle, legend);
addInfo(legendSection, 'Arazi örtüsü lejantı', [
  'Renkler analiz sonucu sınıflarını belirtir. Google uydu görseli sınıflandırma girdisi değildir; veri ve sınıf anlamı seçilen analiz moduna bağlıdır.'
]);

const source = document.getElementById('resultSource');
const sourceSection = document.createElement('section');
sourceSection.id = 'sourceSection';
sourceSection.className = 'source-section';
const sourceTitle = document.createElement('h3');
sourceTitle.textContent = 'Veri kaynağı';
source.before(sourceSection);
sourceSection.append(sourceTitle, source);
addInfo(sourceSection, 'Veri kaynağı', [
  'Google ve OpenStreetMap harita atıfları harita üzerinde görünür. Analizde kullanılan görüntü veya sınıflama kaynağı sonuç altında ayrı yazılır.'
]);

const greening = document.getElementById('greeningPanel');
const grid = document.createElement('div');
grid.id = 'greeningGrid';
grid.className = 'greening-grid';
const comparison = document.createElement('div');
comparison.id = 'greeningComparison';
comparison.className = 'greening-comparison';
greening.querySelector('.info-heading').after(grid, comparison);
const modeLine = document.createElement('p');
modeLine.id = 'analysisModeLine';
modeLine.className = 'analysis-mode-line';
modeLine.hidden = true;
document.getElementById('message').after(modeLine);

// Clear only per-analysis content; the scientific method, sources and limits remain.
window.resetAnalysisInfo = function () {
  modeLine.hidden = true;
  modeLine.textContent = '';
  grid.replaceChildren();
  comparison.replaceChildren();
  greeningReason.textContent = '';
  document.querySelectorAll('.info-holder.is-open').forEach(closeInfo);
};

window.renderGreeningCard = function (data) {
  const regional = data.mode === 'regional_10m';
  modeLine.hidden = false;
  modeLine.textContent = regional
    ? 'Bölgesel sınıflama · ESA WorldCover 2021 · 10 m · Yerel AI modeli çalışmadı.'
    : 'Konarı pilotu · 2021 izinli ortofoto · 0,3 m · SegFormer model tahmini.';
  grid.replaceChildren();
  comparison.replaceChildren();
  const p = data.greening_priority;
  greeningReason.textContent = p?.reason || '';
  if (!p) return;
  const values = [
    ['Öncelik puanı', p.score === null ? 'Uygulanmadı' : p.score.toFixed(1) + ' / 100'],
    ['Öncelik seviyesi', p.level],
    ['Mevcut ağaç oranı', '%' + p.tree_percent.toFixed(1)],
    ['Yapılaşma göstergesi', '%' + p.built_percent.toFixed(1)],
    ['Referans ağaç örtüsü', '%' + p.target_percent.toFixed(0)],
    ['Yüzde puan farkı', p.gap_percentage_points.toFixed(1)],
    ['Göreli açık', '%' + p.relative_deficit_percent.toFixed(1)]
  ];
  for (const [label, value] of values) {
    const cell = document.createElement('div');
    cell.className = 'greening-value';
    const name = document.createElement('span');
    name.textContent = label;
    const number = document.createElement('strong');
    number.textContent = value;
    cell.append(name, number);
    grid.append(cell);
  }
  for (const [label, value, type] of [
    ['Mevcut', p.tree_percent, 'observed'],
    ['Referans', p.target_percent, 'reference']
  ]) {
    const row = document.createElement('div');
    row.className = 'comparison-row';
    const title = document.createElement('span');
    title.textContent = label + ' · %' + value.toFixed(1);
    const track = document.createElement('div');
    track.className = 'comparison-track';
    const fill = document.createElement('span');
    fill.className = type;
    fill.style.width = Math.max(0, Math.min(100, value)) + '%';
    track.append(fill);
    row.append(title, track);
    comparison.append(row);
  }
};
