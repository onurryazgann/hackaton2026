// Local Lucide icon paths. Lucide is licensed under ISC (see vendor/lucide/LICENSE).
const lucidePaths = {
  search: '<circle cx="11" cy="11" r="8"/><path d="m21 21-4.35-4.35"/>',
  'map-pin': '<path d="M20 10c0 5-8 11-8 11S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2"/>',
  'mouse-pointer-2': '<path d="m4 4 7.07 17 2.51-7.39L21 11.07z"/>',
  'scan-search': '<path d="M3 7V5a2 2 0 0 1 2-2h2m10 0h2a2 2 0 0 1 2 2v2M3 17v2a2 2 0 0 0 2 2h2m10 0h2a2 2 0 0 0 2-2v-2"/><circle cx="11" cy="11" r="3"/><path d="m16 16-2.1-2.1"/>',
  eraser: '<path d="m7 21-4-4a2 2 0 0 1 0-3L14 3a2 2 0 0 1 3 0l4 4a2 2 0 0 1 0 3L10 21"/><path d="M22 21H7M5 11l9 9"/>',
  'wifi-off': '<path d="M12 20h.01M2 8.82a15 15 0 0 1 4.17-2.65m3.76-.96A15 15 0 0 1 22 8.82M5 12.86a10 10 0 0 1 3.17-1.71m3.47-.15A10 10 0 0 1 19 12.86M8.5 16.43a5 5 0 0 1 7 0M2 2l20 20"/>',
  satellite: '<path d="m13 7 4 4-6 6-4-4zM16 9l3-3M15 21a6 6 0 0 0-6-6M19 21A10 10 0 0 0 9 11M6 14l-3 3M9 17l-3 3"/>',
  map: '<path d="m3 6 6-3 6 3 6-3v15l-6 3-6-3-6 3zM9 3v15m6-12v15"/>',
  globe: '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10Z"/>',
  'loader-circle': '<path d="M21 12a9 9 0 1 1-6.219-8.56"/>',
  'external-link': '<path d="M15 3h6v6m-11 5L21 3"/><path d="M21 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h6"/>',
  'arrow-left': '<path d="m12 19-7-7 7-7M19 12H5"/>',
  info: '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4m0-4h.01"/>'
  ,layers: '<path d="m12 2 9 5-9 5-9-5 9-5Zm-9 10 9 5 9-5M3 17l9 5 9-5"/>'
  ,'square-dashed': '<path d="M5 3a2 2 0 0 0-2 2v2m0 4v2m0 4v2a2 2 0 0 0 2 2h2m4 0h2m4 0h2a2 2 0 0 0 2-2v-2m0-4v-2m0-4V5a2 2 0 0 0-2-2h-2m-4 0h-2M7 3h2"/>'
  ,pentagon: '<path d="m12 2 9.5 7-3.6 11H6.1L2.5 9 12 2Z"/>'
  ,scan: '<path d="M3 7V5a2 2 0 0 1 2-2h2m10 0h2a2 2 0 0 1 2 2v2M3 17v2a2 2 0 0 0 2 2h2m10 0h2a2 2 0 0 0 2-2v-2"/>'
  ,x: '<path d="m18 6-12 12M6 6l12 12"/>'
  ,sprout: '<path d="M7 20h10M10 20c5.5-2.5.8-6.4 3-10M9.5 9.4C7.3 10.7 4.2 10 2 9c1-3.3 3.8-5 7-3.8 1.5.6 2.7 2.2 3 4.8M14.1 6.5c1-3 4-4.5 7.9-4.5-.2 4.2-2 7-5.5 7.5-1.5.2-2.5-.1-3.5-.5"/>'
  ,trees: '<path d="m10 10 2-2 2 2m-2-2V3M4 16l3-4 3 4m-3-4V4m10 8 3 4h-6l3-4Zm0 4v5M7 16v5m-5 0h20"/>'
  ,plus: '<path d="M12 5v14M5 12h14"/>'
  ,minus: '<path d="M5 12h14"/>'
  ,maximize: '<path d="M8 3H5a2 2 0 0 0-2 2v3m13-5h3a2 2 0 0 1 2 2v3M3 16v3a2 2 0 0 0 2 2h3m13-5v3a2 2 0 0 1-2 2h-3"/>'
};
function icon(name, className = '') {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('viewBox', '0 0 24 24');
  svg.setAttribute('fill', 'none');
  svg.setAttribute('stroke', 'currentColor');
  svg.setAttribute('stroke-width', '2');
  svg.setAttribute('stroke-linecap', 'round');
  svg.setAttribute('stroke-linejoin', 'round');
  svg.setAttribute('aria-hidden', 'true');
  svg.classList.add('ui-icon');
  if (className) svg.classList.add(className);
  svg.innerHTML = lucidePaths[name] || lucidePaths.info;
  return svg;
}
function setIconLabel(element, name, label, spinning = false) {
  element.replaceChildren(icon(name, spinning ? 'is-spinning' : ''), document.createTextNode(label));
}
document.querySelectorAll('[data-icon]').forEach(element => {
  element.prepend(icon(element.dataset.icon));
});
