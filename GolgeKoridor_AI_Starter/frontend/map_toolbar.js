const mapMenus = [
  [$('selectionMenuButton'), $('selectionMenu')],
  [$('quickMenuButton'), $('quickMenu')],
  [$('layerMenuButton'), $('layerMenu')]
];
function closeMapMenus(except = null) {
  for (const [button, menu] of mapMenus) {
    if (menu === except) continue;
    menu.hidden = true;
    button.setAttribute('aria-expanded', 'false');
  }
}
for (const [button, menu] of mapMenus) button.addEventListener('click', event => {
  event.stopPropagation();
  const opening = menu.hidden;
  closeMapMenus();
  menu.hidden = !opening;
  button.setAttribute('aria-expanded', String(opening));
});
document.addEventListener('click', event => {
  if (!event.target.closest('.menu-anchor')) closeMapMenus();
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape') closeMapMenus();
});
$('drawArea').addEventListener('click', () => closeMapMenus());
$('drawPolygon').addEventListener('click', () => closeMapMenus());
$('quickCenter').addEventListener('click', () => { closeMapMenus(); $('quickCenter').blur(); });
$('quickPilot').addEventListener('click', () => { $('goPilot').click(); closeMapMenus(); });

function updateBasemapButtons() {
  const selected = offlinePilot ? 'offlineMode' : window.googleViewActive
    ? googleMapInstance?.getMapTypeId() === 'roadmap' ? 'googleRoad' : 'googleSatellite'
    : 'openMap';
  for (const id of ['offlineMode', 'googleSatellite', 'googleRoad', 'openMap']) {
    const button = $(id), active = id === selected;
    button.setAttribute('aria-pressed', String(active));
    button.classList.toggle('active', active);
  }
}
window.updateBasemapButtons = updateBasemapButtons;
for (const id of ['offlineMode', 'googleSatellite', 'googleRoad', 'openMap']) {
  $(id).addEventListener('click', () => {
    if (id === 'openMap' && offlinePilot) $('offlineMode').click();
    setDrawing(false);
    closeMapMenus();
    updateBasemapButtons();
  });
}

window.refreshLayerAvailability = function () {
  $('showOverlay').disabled = !resultLayer;
  $('opacity').disabled = !resultLayer;
  $('showRoads').disabled = !roadLayer;
  $('showPlans').disabled = !planLayer || !planData;
};
window.refreshLayerAvailability();

function currentMapZoom(change) {
  if (window.googleViewActive && googleMapInstance) {
    googleMapInstance.setZoom(Math.max(2, Math.min(21, googleMapInstance.getZoom() + change)));
  } else satelliteMap.setZoom(satelliteMap.getZoom() + change);
}
$('zoomIn').addEventListener('click', () => currentMapZoom(1));
$('zoomOut').addEventListener('click', () => currentMapZoom(-1));
$('mapFullscreen').addEventListener('click', async () => {
  const frame = document.querySelector('.map-frame');
  try {
    if (document.fullscreenElement === frame) await document.exitFullscreen();
    else await frame.requestFullscreen();
  } catch (error) { setMessage('Tam ekran açılamadı: ' + error.message, 'error'); }
});
document.addEventListener('fullscreenchange', () => {
  $('mapFullscreen').setAttribute('aria-label', document.fullscreenElement ? 'Tam ekrandan çık' : 'Tam ekran');
  satelliteMap.invalidateSize();
  if (window.googleViewActive && googleMapInstance) google.maps.event.trigger(googleMapInstance, 'resize');
});
L.control.scale({position:'bottomleft', imperial:false, maxWidth:110}).addTo(satelliteMap);

// The menu controls own the same input IDs used by both renderers.
// No duplicate checkbox state is maintained in a separate toolbar.
