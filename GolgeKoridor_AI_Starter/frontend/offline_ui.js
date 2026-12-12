// The licensed local pilot preview and all analysis data work without map tiles.
// This switch avoids any remote tile requests until the user turns them back on.
const offlineButton = $('offlineMode');
offlineButton.addEventListener('click', () => {
  offlinePilot = !offlinePilot;
  offlineButton.setAttribute('aria-pressed',String(offlinePilot));
  offlineButton.classList.toggle('active',offlinePilot);
  offlineButton.textContent = offlinePilot ? 'Çevrimiçi harita' : 'Çevrimdışı pilot';
  if (offlinePilot) {
    if (satelliteMap.hasLayer(osmLayer)) satelliteMap.removeLayer(osmLayer);
    if (satelliteMap.hasLayer(oamLayer)) satelliteMap.removeLayer(oamLayer);
    $('mapOfflineNote').textContent = 'Çevrimdışı: yerel pilot görüntüsü, il sınırları, model ve OSM yol verisi kullanılabilir. Pilot dışı altlık gösterilmez.';
    if (!resultLayer && !aoiLayer) $('goPilot').click();
  } else {
    osmLayer.addTo(satelliteMap);
    if (satelliteMap.getZoom() >= 14) oamLayer.addTo(satelliteMap);
    $('mapOfflineNote').textContent = 'Çevrimiçi altlık OSM/OAM hizmetlerinden yüklenir.';
  }
  if (aoiLayer && !resultLayer) updateArea();
});
