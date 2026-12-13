// The Google view is only for interactive display. The analysis API continues
// to read the allowlisted local Konari GeoTIFF, never Google map pixels.
const googleContainer = $('googleMap');
const googleNote = $('googleMapNote');
const googleButtons = {satellite: $('googleSatellite'), roadmap: $('googleRoad')};
const openMapButton = $('openMap');
const mapFrame = googleContainer.closest('.map-frame');
const centerButton = $('quickCenter');
let googleMapInstance = null;
let googleScriptPromise = null;
let updatingFromGoogle = false;
let googleArea = null;
let googlePolygonPreview = null;
let googleDragStart = null;
let googleAnalysis = null;
let googleRoadData = null;
let googlePlanData = null;
let googlePlanStrategy = 'maximum_shade';
let googleRgbOverlay = null;
let googleMaskOverlay = null;
let googleRoadLines = [];
let googlePlanCircles = [];
window.googleViewActive = false;

function clearGoogleLayers() {
  googleRgbOverlay?.setMap(null);
  googleMaskOverlay?.setMap(null);
  googleRgbOverlay = googleMaskOverlay = null;
  for (const line of googleRoadLines) line.setMap(null);
  for (const circle of googlePlanCircles) circle.setMap(null);
  googleRoadLines = [];
  googlePlanCircles = [];
}

function drawGoogleLayers() {
  clearGoogleLayers();
  if (!window.googleViewActive || !googleMapInstance || !googleAnalysis) return;
  const [west, south, east, north] = googleAnalysis.bounds;
  const bounds = {west, south, east, north};
  // Both PNGs are products of the licensed OAM crop, aligned to its exact grid.
  // Google imagery is the navigation basemap, never an inference input.
  if (googleAnalysis.rgb_url) googleRgbOverlay = new google.maps.GroundOverlay(
    googleAnalysis.rgb_url, bounds, {map:googleMapInstance, clickable:false});
  googleMaskOverlay = new google.maps.GroundOverlay(googleAnalysis.mask_url, bounds,
    {map:$('showOverlay').checked ? googleMapInstance : null,
      clickable:false, opacity:Number($('opacity').value)/100});
  if (googleRoadData && $('showRoads').checked) {
    for (const feature of googleRoadData.features) {
      const lines = feature.geometry.type === 'MultiLineString'
        ? feature.geometry.coordinates : [feature.geometry.coordinates];
      for (const coordinates of lines) {
        const line = new google.maps.Polyline({
          map:googleMapInstance, path:coordinates.map(([lng,lat])=>({lat,lng})),
          strokeColor:roadColors[feature.properties.priority_band] || roadColors.unknown,
          strokeOpacity:.95, strokeWeight:5
        });
        line.addListener('click',()=>showRoadDetail(feature));
        googleRoadLines.push(line);
      }
    }
  }
  if (googlePlanData && $('showPlans').checked) {
    const plan = googlePlanData.plans[googlePlanStrategy];
    if (!plan) return;
    const color = googlePlanStrategy === 'maximum_shade' ? '#f0a22c' : '#269e8f';
    for (const point of plan.points) {
      const [lng,lat] = point.coordinates;
      googlePlanCircles.push(new google.maps.Circle({
        map:googleMapInstance, center:{lat,lng}, radius:point.scenario_crown_radius_m,
        strokeColor:color, strokeWeight:2, strokeOpacity:1,
        fillColor:color, fillOpacity:.23, clickable:false
      }));
    }
  }
}

window.onGoogleAnalysisReset = () => {
  const hadAnalysis = Boolean(googleAnalysis);
  googleAnalysis = googleRoadData = googlePlanData = null;
  clearGoogleLayers();
  if (hadAnalysis && window.googleViewActive) {
    googleStatus('Google haritası yalnızca altlıktır. Yeni alan seçin veya Analiz et ile seçili alanı inceleyin; Konarı pilotunda SegFormer, diğer bölgelerde ESA WorldCover 2021 kullanılır.');
  }
};
window.onGoogleAnalysisReady = data => {
  googleAnalysis = data;
  googleRoadData = googlePlanData = null;
  drawGoogleLayers();
  if (window.googleViewActive && googleMapInstance) {
    const [west,south,east,north] = data.bounds;
    googleMapInstance.fitBounds({west,south,east,north}, 30);
    googleStatus(data.mode==='regional_10m'?'ESA WorldCover 2021, 10 m bölgesel sınıflama gösteriliyor; Google yalnızca altlıktır.':'Seçilen 2021 OAM ortofotosu ve AI maskesi gösteriliyor; Google yalnızca altlıktır.');
  }
};
window.onGoogleRoadsReady = roads => { googleRoadData = roads; drawGoogleLayers(); };
window.onGooglePlansReady = (data,strategy) => {
  googlePlanData = data;
  googlePlanStrategy = strategy || 'maximum_shade';
  drawGoogleLayers();
};
window.focusGoogleRoad = feature => {
  if (!googleMapInstance) return;
  const bounds = new google.maps.LatLngBounds();
  const lines = feature.geometry.type === 'MultiLineString'
    ? feature.geometry.coordinates : [feature.geometry.coordinates];
  for (const coordinates of lines)
    for (const [lng,lat] of coordinates) bounds.extend({lat,lng});
  googleMapInstance.fitBounds(bounds, 60);
};
$('opacity').addEventListener('input',()=>googleMaskOverlay?.setOpacity(Number($('opacity').value)/100));
$('showOverlay').addEventListener('change',()=>googleMaskOverlay?.setMap(
  window.googleViewActive && $('showOverlay').checked ? googleMapInstance : null));
$('showRoads').addEventListener('change',drawGoogleLayers);
$('showPlans').addEventListener('change',drawGoogleLayers);

function syncAreaToGoogle() {
  if (googleArea) googleArea.setMap(null);
  googleArea = null;
  const bounds = aoiLayer?.getBounds();
  if (!googleMapInstance || !bounds) return;
  const geometry = currentGeometry();
  if (geometry) {
    googleArea = new google.maps.Polygon({
      map:googleMapInstance, clickable:false, strokeColor:'#d37b2e',
      strokeWeight:2, fillColor:'#d37b2e', fillOpacity:.12,
      paths:geometry.coordinates[0].slice(0,-1).map(([lng,lat])=>({lat,lng}))
    });
    return;
  }
  googleArea = new google.maps.Rectangle({
    map: googleMapInstance, clickable: false, strokeColor: '#d37b2e',
    strokeWeight: 2, fillColor: '#d37b2e', fillOpacity: 0.12,
    bounds: {north: bounds.getNorth(), south: bounds.getSouth(),
      east: bounds.getEast(), west: bounds.getWest()}
  });
}
window.syncAreaToGoogle = syncAreaToGoogle;
window.onPolygonPreview = points => {
  googlePolygonPreview?.setMap(null);
  googlePolygonPreview = null;
  if(window.googleViewActive && googleMapInstance && points.length) {
    googlePolygonPreview = new google.maps.Polyline({
      map:googleMapInstance, clickable:false, strokeColor:'#d37b2e',
      strokeWeight:2, icons:[], path:points.map(p=>({lat:p.lat,lng:p.lng}))
    });
  }
};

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
  map.addListener('click', event => {
    if(!drawing || drawingMode!=='polygon' || !event.latLng)return;
    polygonVertices.push(L.latLng(event.latLng.lat(),event.latLng.lng()));
    drawPolygonPreview();
  });
  map.addListener('mousedown', event => {
    if (!drawing || drawingMode!=='rectangle' || !event.latLng) return;
    googleDragStart = event.latLng;
    if (googleArea) googleArea.setMap(null);
    googleArea = new google.maps.Rectangle({map, clickable: false,
      strokeColor: '#d37b2e', strokeWeight: 2,
      fillColor: '#d37b2e', fillOpacity: 0.12,
      bounds: {north: event.latLng.lat(), south: event.latLng.lat(),
        east: event.latLng.lng(), west: event.latLng.lng()}});
  });
  map.addListener('mousemove', event => {
    if (!drawing || drawingMode!=='rectangle' || !googleDragStart || !event.latLng || !googleArea) return;
    googleArea.setBounds(new google.maps.LatLngBounds(googleDragStart, event.latLng));
  });
  map.addListener('mouseup', event => {
    if (!drawing || drawingMode!=='rectangle' || !googleDragStart || !event.latLng) return;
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
  clearGoogleLayers();
  googleContainer.hidden = true;
  mapFrame.classList.remove('google-active');
  openMapButton.setAttribute('aria-pressed', 'true');
  for (const button of Object.values(googleButtons)) {
    button.classList.remove('active');
    button.setAttribute('aria-pressed', 'false');
  }
  if (!offlinePilot) {
    if (!satelliteMap.hasLayer(osmLayer)) osmLayer.addTo(satelliteMap);
    if (satelliteMap.getZoom() >= 14 && !satelliteMap.hasLayer(oamLayer)) oamLayer.addTo(satelliteMap);
  }
  satelliteMap.invalidateSize();
  window.updateBasemapButtons?.();
  googleStatus('Açık harita etkin. Alan çizip 10 m bölgesel veri veya Konarı içinde ayrıntılı analiz başlatabilirsiniz.');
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
        streetViewControl: false, fullscreenControl: false, zoomControl: false, rotateControl: false, cameraControl: false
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
    drawGoogleLayers();
    if (satelliteMap.hasLayer(osmLayer)) satelliteMap.removeLayer(osmLayer);
    if (satelliteMap.hasLayer(oamLayer)) satelliteMap.removeLayer(oamLayer);
    mapFrame.classList.add('google-active');
    openMapButton.setAttribute('aria-pressed', 'false');
    for (const [name, button] of Object.entries(googleButtons)) {
      const selected = name === type;
      button.classList.toggle('active', selected);
      button.setAttribute('aria-pressed', String(selected));
    }
    googleStatus(googleAnalysis
      ? (googleAnalysis.mode==='regional_10m'?'ESA WorldCover 2021, 10 m bölgesel sınıflama gösteriliyor.':'Konarı ortofotosu ve SegFormer maskesi gösteriliyor.')
      : 'Google uydu haritasında Alan seç ile dikdörtgen çizin veya Görünümü seç kullanın. Pilot dışında 10 m ESA WorldCover sınıflaması gösterilir.');
    window.updateBasemapButtons?.();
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
  if (offlinePilot) {
    showOpenMap();
    if (!resultLayer && !aoiLayer) $('goPilot').click();
  }
});
