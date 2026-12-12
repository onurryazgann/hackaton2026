// The Google view is only for interactive display. The analysis API continues
// to read the allowlisted local Konari GeoTIFF, never Google map pixels.
const googleContainer = $('googleMap');
const googleNote = $('googleMapNote');
const googleButtons = {satellite: $('googleSatellite'), roadmap: $('googleRoad')};
const openMapButton = $('openMap');
const mapFrame = googleContainer.closest('.map-frame');
const centerButton = document.createElement('button');
centerButton.type = 'button';
centerButton.textContent = 'Karabük merkez';
centerButton.title = 'Karabük şehir merkezine yaklaş';
googleButtons.satellite.before(centerButton);
let googleMapInstance = null;
let googleScriptPromise = null;
let updatingFromGoogle = false;
let googleArea = null;
let googleDragStart = null;
window.googleViewActive = false;

function syncAreaToGoogle() {
  if (googleArea) googleArea.setMap(null);
  googleArea = null;
  const bounds = aoiLayer?.getBounds();
  if (!googleMapInstance || !bounds) return;
  googleArea = new google.maps.Rectangle({
    map: googleMapInstance, clickable: false, strokeColor: '#d37b2e',
    strokeWeight: 2, fillColor: '#d37b2e', fillOpacity: 0.12,
    bounds: {north: bounds.getNorth(), south: bounds.getSouth(),
      east: bounds.getEast(), west: bounds.getWest()}
  });
}

window.onAreaCleared = () => {
  googleDragStart = null;
  if (googleArea) googleArea.setMap(null);
  googleArea = null;
};
window.onDrawingChanged = on => {
  if (!window.googleViewActive || !googleMapInstance) return;
  googleMapInstance.setOptions({draggable: !on, gestureHandling: on ? 'none' : 'auto',
    draggableCursor: on ? 'crosshair' : null});
  if (!on && googleDragStart) {
    googleDragStart = null;
    syncAreaToGoogle();
  }
};

function installGoogleAreaDrawing(map) {
  map.addListener('mousedown', event => {
    if (!drawing || !event.latLng) return;
    googleDragStart = event.latLng;
    if (googleArea) googleArea.setMap(null);
    googleArea = new google.maps.Rectangle({map, clickable: false,
      strokeColor: '#d37b2e', strokeWeight: 2,
      fillColor: '#d37b2e', fillOpacity: 0.12,
      bounds: {north: event.latLng.lat(), south: event.latLng.lat(),
        east: event.latLng.lng(), west: event.latLng.lng()}});
  });
  map.addListener('mousemove', event => {
    if (!drawing || !googleDragStart || !event.latLng || !googleArea) return;
    googleArea.setBounds(new google.maps.LatLngBounds(googleDragStart, event.latLng));
  });
  map.addListener('mouseup', event => {
    if (!drawing || !googleDragStart || !event.latLng) return;
    const start = googleDragStart;
    const bounds = new google.maps.LatLngBounds(start, event.latLng);
    if (Math.abs(bounds.getNorthEast().lat() - bounds.getSouthWest().lat()) < 1e-7 ||
        Math.abs(bounds.getNorthEast().lng() - bounds.getSouthWest().lng()) < 1e-7) {
      clearArea();
      return;
    }
    if (aoiLayer) satelliteMap.removeLayer(aoiLayer);
    aoiLayer = L.rectangle([[bounds.getSouthWest().lat(), bounds.getSouthWest().lng()],
      [bounds.getNorthEast().lat(), bounds.getNorthEast().lng()]],
      {color: '#d37b2e', weight: 2, fillOpacity: .08}).addTo(satelliteMap);
    setDrawing(false);
    updateArea();
  });
}

function googleStatus(message, includeHelp = false) {
  googleNote.replaceChildren(document.createTextNode(message));
  if (includeHelp) {
    const link = document.createElement('a');
    link.href = 'https://developers.google.com/maps/documentation/javascript/demo-key';
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    link.textContent = ' Ücretsiz demo anahtarı alma kılavuzu';
    googleNote.append(link);
  }
}

function loadGoogleMaps(key) {
  if (window.google?.maps?.Map) return Promise.resolve();
  if (googleScriptPromise) return googleScriptPromise;
  googleScriptPromise = new Promise((resolve, reject) => {
    const callback = '__golgeGoogleMapsReady';
    let script = null;
    let timer = null;
    const finish = (error) => {
      clearTimeout(timer);
      delete window[callback];
      if (error) {
        script?.remove();
        googleScriptPromise = null;
        reject(error);
      } else resolve();
    };
    window[callback] = () => finish(null);
    script = document.createElement('script');
    script.src = 'https://maps.googleapis.com/maps/api/js?key=' + encodeURIComponent(key) + '&callback=' + callback + '&v=weekly';
    script.async = true;
    script.onerror = () => finish(new Error('Google Maps yüklenemedi; bağlantıyı ve anahtarı kontrol edin.'));
    timer = setTimeout(() => finish(new Error('Google Maps yanıt vermedi.')), 15000);
    document.head.append(script);
  });
  return googleScriptPromise;
}

function leafletPosition() {
  const center = satelliteMap.getCenter();
  return {center: {lat: center.lat, lng: center.lng}, zoom: satelliteMap.getZoom()};
}

function syncGoogleFromLeaflet() {
  if (!window.googleViewActive || updatingFromGoogle || !googleMapInstance) return;
  const {center, zoom} = leafletPosition();
  googleMapInstance.setCenter(center);
  googleMapInstance.setZoom(zoom);
}

function syncLeafletFromGoogle() {
  if (!window.googleViewActive || !googleMapInstance) return;
  const center = googleMapInstance.getCenter();
  const zoom = googleMapInstance.getZoom();
  if (!center || !Number.isFinite(zoom)) return;
  updatingFromGoogle = true;
  satelliteMap.setView([center.lat(), center.lng()], zoom, {animate: false});
  updatingFromGoogle = false;
}

function showOpenMap() {
  if (!window.googleViewActive) return;
  setDrawing(false);
  syncLeafletFromGoogle();
  window.googleViewActive = false;
  googleContainer.hidden = true;
  mapFrame.classList.remove('google-active');
  openMapButton.hidden = true;
  for (const button of Object.values(googleButtons)) {
    button.classList.remove('active');
    button.setAttribute('aria-pressed', 'false');
  }
  if (!offlinePilot) {
    if (!satelliteMap.hasLayer(osmLayer)) osmLayer.addTo(satelliteMap);
    if (satelliteMap.getZoom() >= 14 && !satelliteMap.hasLayer(oamLayer)) oamLayer.addTo(satelliteMap);
  }
  satelliteMap.invalidateSize();
  googleStatus('Açık harita etkin. AI analizi yalnızca izinli Konarı pilot görüntüsünde kullanılabilir.');
}
window.showOpenMap = showOpenMap;

async function showGoogleMap(type) {
  googleStatus('Google haritası hazırlanıyor…');
  try {
    const response = await fetch('/api/google-map-config', {cache: 'no-store'});
    if (!response.ok) throw new Error('Harita yapılandırması alınamadı.');
    const config = await response.json();
    if (!config.enabled || !config.api_key) {
      googleStatus('Google haritası için GOOGLE_MAPS_API_KEY gerekli. Sunucuyu anahtarla yeniden başlatın.', true);
      return;
    }
    if (offlinePilot) $('offlineMode').click();
    setDrawing(false);
    await loadGoogleMaps(config.api_key);
    const {center, zoom} = leafletPosition();
    googleContainer.hidden = false;
    if (!googleMapInstance) {
      googleMapInstance = new google.maps.Map(googleContainer, {
        center, zoom, mapTypeId: type, mapTypeControl: false,
        streetViewControl: false, fullscreenControl: false
      });
      googleMapInstance.addListener('idle', syncLeafletFromGoogle);
      installGoogleAreaDrawing(googleMapInstance);
    } else {
      googleMapInstance.setCenter(center);
      googleMapInstance.setZoom(zoom);
      googleMapInstance.setMapTypeId(type);
    }
    window.googleViewActive = true;
    syncAreaToGoogle();
    if (satelliteMap.hasLayer(osmLayer)) satelliteMap.removeLayer(osmLayer);
    if (satelliteMap.hasLayer(oamLayer)) satelliteMap.removeLayer(oamLayer);
    mapFrame.classList.add('google-active');
    openMapButton.hidden = false;
    for (const [name, button] of Object.entries(googleButtons)) {
      const selected = name === type;
      button.classList.toggle('active', selected);
      button.setAttribute('aria-pressed', String(selected));
    }
    googleStatus('Google haritasında Alan seç ile koordinat belirleyin. AI analizi yalnızca Konarı pilotunda kullanılabilir.');
  } catch (error) {
    googleStatus('Google haritası açılamadı: ' + error.message + ' Mevcut harita kullanılabilir.');
  }
}

satelliteMap.on('moveend', syncGoogleFromLeaflet);
googleButtons.satellite.addEventListener('click', () => showGoogleMap('satellite'));
googleButtons.roadmap.addEventListener('click', () => showGoogleMap('roadmap'));
centerButton.addEventListener('click', () => {
  if (cityFeatures.has('TR-78')) chooseCity('TR-78', true);
  satelliteMap.setView([41.2049, 32.6277], 15, {animate: false});
});
const viewButton = $('useView');
viewButton.addEventListener('click', () => {
  if (!window.googleViewActive || !googleMapInstance?.getBounds()) return;
  const b = googleMapInstance.getBounds();
  if (aoiLayer) satelliteMap.removeLayer(aoiLayer);
  aoiLayer = L.rectangle([[b.getSouthWest().lat(), b.getSouthWest().lng()],
    [b.getNorthEast().lat(), b.getNorthEast().lng()]],
    {color: '#d37b2e', weight: 2, fillOpacity: .08}).addTo(satelliteMap);
  syncAreaToGoogle();
  updateArea();
});
openMapButton.addEventListener('click', showOpenMap);
$('offlineMode').addEventListener('click', () => {
  if (offlinePilot) showOpenMap();
});
