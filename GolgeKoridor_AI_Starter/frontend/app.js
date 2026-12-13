const $ = id => document.getElementById(id);
const names = 'Adana|Adıyaman|Afyonkarahisar|Ağrı|Amasya|Ankara|Antalya|Artvin|Aydın|Balıkesir|Bilecik|Bingöl|Bitlis|Bolu|Burdur|Bursa|Çanakkale|Çankırı|Çorum|Denizli|Diyarbakır|Edirne|Elazığ|Erzincan|Erzurum|Eskişehir|Gaziantep|Giresun|Gümüşhane|Hakkari|Hatay|Isparta|Mersin|İstanbul|İzmir|Kars|Kastamonu|Kayseri|Kırklareli|Kırşehir|Kocaeli|Konya|Kütahya|Malatya|Manisa|Kahramanmaraş|Mardin|Muğla|Muş|Nevşehir|Niğde|Ordu|Rize|Sakarya|Samsun|Siirt|Sinop|Sivas|Tekirdağ|Tokat|Trabzon|Tunceli|Şanlıurfa|Uşak|Van|Yozgat|Zonguldak|Aksaray|Bayburt|Karaman|Kırıkkale|Batman|Şırnak|Bartın|Ardahan|Iğdır|Yalova|Karabük|Kilis|Osmaniye|Düzce'.split('|');
const colors = {'Background':'#000000','Bareland':'#800000','Rangeland':'#00ff24','Developed space':'#949494','Road':'#ffffff','Tree':'#226126','Water':'#0045ff','Agriculture land':'#4bb549','Building':'#de1f07'};
const classNames = {'Background':'Arka plan','Bareland':'Çıplak zemin','Rangeland':'Otlak','Developed space':'Yapılaşmış alan','Road':'Yol','Tree':'Ağaç','Water':'Su','Agriculture land':'Tarım','Building':'Bina'};
const trName = code => names[Number(code.slice(-2))-1] || code;
const fold = s => s.toLocaleLowerCase('tr').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replaceAll('ı','i');
let offlinePilot = false;
let cityLayer, cityFeatures = new Map(), selectedLayer, pilot, previewLayer, resultLayer, roadLayer, aoiLayer, drawing = false, dragStart = null, requestNumber = 0, activeController = null;
let drawingMode = 'rectangle', polygonVertices = [], polygonPreview = null;
const provinceMap = L.map('provinceMap',{zoomControl:false,scrollWheelZoom:false,dragging:false,doubleClickZoom:false,boxZoom:false,attributionControl:false,zoomSnap:.25});
const satelliteMap = L.map('satelliteMap',{zoomControl:false,preferCanvas:true}).setView([40,34],6);
const osmLayer = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:20,attribution:'© OpenStreetMap contributors'}).addTo(satelliteMap);
const oamLayer = L.tileLayer('https://global.imagery.hotosm.org/{z}/{x}/{y}.png',{maxZoom:21,attribution:'Imagery © OpenAerialMap / OIN (CC BY 4.0)',opacity:1});
// At overview zooms the OAM service shows a density grid, so show raster pixels only at z14+.
satelliteMap.on('zoomend',()=>{if(offlinePilot || window.googleViewActive)return;if(satelliteMap.getZoom()>=14){if(!satelliteMap.hasLayer(oamLayer))oamLayer.addTo(satelliteMap)}else if(satelliteMap.hasLayer(oamLayer))satelliteMap.removeLayer(oamLayer)});

function setMessage(text,state='idle'){
  $('message').textContent=text;$('message').classList.toggle('error',state==='error');
  $('stateBadge').textContent=({idle:'',loading:'Analiz ediliyor',success:'Analiz tamamlandı',error:'Analiz hatası',empty:'Veri yok'})[state];
}
function boundsFrom(b){return [[b[1],b[0]],[b[3],b[2]]]}
function currentBox(){if(!aoiLayer)return null;const b=aoiLayer.getBounds();return {west:b.getWest(),south:b.getSouth(),east:b.getEast(),north:b.getNorth()}}
function currentGeometry(){
  if(!(aoiLayer instanceof L.Polygon) || aoiLayer instanceof L.Rectangle)return null;
  const ring=aoiLayer.getLatLngs()[0].map(p=>[p.lng,p.lat]);
  return {type:'Polygon',coordinates:[[...ring,ring[0]]]};
}
function polygonAreaSquareMeters(points){
  const radians=Math.PI/180, radius=6371008.8;
  let sum=0;
  for(let i=0;i<points.length;i++){
    const a=points[i],b=points[(i+1)%points.length];
    sum+=(b.lng-a.lng)*radians*(2+Math.sin(a.lat*radians)+Math.sin(b.lat*radians));
  }
  return Math.abs(sum)*radius*radius/2;
}
function areaSquareMeters(b){
  const radius=6371008.8, toRad=Math.PI/180;
  const longitudeSpan=(b.east-b.west)*toRad;
  return radius*radius*longitudeSpan*(Math.sin(b.north*toRad)-Math.sin(b.south*toRad));
}
function formatArea(b){
  const squareMeters=currentGeometry()?polygonAreaSquareMeters(aoiLayer.getLatLngs()[0]):areaSquareMeters(b);
  if(squareMeters<10000)return `${Math.round(squareMeters).toLocaleString('tr-TR')} m²`;
  if(squareMeters<1000000)return `${(squareMeters/10000).toLocaleString('tr-TR',{maximumFractionDigits:2})} ha`;
  return `${(squareMeters/1000000).toLocaleString('tr-TR',{maximumFractionDigits:2})} km²`;
}
function withinPilot(b){const p=pilot?.bounds;return !!p && b.west>=p[0] && b.south>=p[1] && b.east<=p[2] && b.north<=p[3]}
function segmentCrosses(a,b,c,d){
  const orient=(p,q,r)=>(q.lng-p.lng)*(r.lat-p.lat)-(q.lat-p.lat)*(r.lng-p.lng);
  return orient(a,b,c)*orient(a,b,d)<0 && orient(c,d,a)*orient(c,d,b)<0;
}
function validPolygon(points){
  if(points.length<3 || polygonAreaSquareMeters(points)<1)return false;
  for(let i=0;i<points.length;i++)for(let j=i+1;j<points.length;j++){
    if(Math.abs(i-j)<=1 || (i===0 && j===points.length-1))continue;
    if(segmentCrosses(points[i],points[(i+1)%points.length],points[j],points[(j+1)%points.length]))return false;
  }
  return true;
}
function drawPolygonPreview(){
  if(polygonPreview)satelliteMap.removeLayer(polygonPreview);
  polygonPreview=polygonVertices.length?L.polyline(polygonVertices,{color:'#d37b2e',weight:2,dashArray:'6 4',interactive:false}).addTo(satelliteMap):null;
  $('undoVertex').disabled=!polygonVertices.length;
  $('finishPolygon').disabled=!validPolygon(polygonVertices);
  $('polygonHint').textContent=polygonVertices.length<3?'En az üç köşe ekleyin.':validPolygon(polygonVertices)?`${polygonVertices.length} köşe seçildi.`:'Geçersiz poligon; köşeleri düzenleyin.';
  window.onPolygonPreview?.(polygonVertices);
}
function finishPolygon(){
  if(!validPolygon(polygonVertices))return;
  const vertices=polygonVertices.slice();
  setDrawing(false);
  if(aoiLayer)satelliteMap.removeLayer(aoiLayer);
  aoiLayer=L.polygon(vertices,{color:'#d37b2e',weight:2,fillOpacity:.08}).addTo(satelliteMap);
  window.syncAreaToGoogle?.();
  updateArea();
}
function abortOld(){requestNumber++;if(activeController){activeController.abort();activeController=null}}
function resetResult(){
  abortOld();
  setIconLabel($('analyzeBtn'),'scan-search','Analiz et');
  $('resultBody').hidden=true;
  $('resultTechnical').textContent='';
  $('resultSource').textContent='';
  for(const id of ['treeMetric','roadMetric','coverageMetric','timeMetric'])$(id).textContent='—';
  const regionalSummary=$('regionalSummary');
  if(regionalSummary){regionalSummary.textContent='';regionalSummary.hidden=true;}
  $('greeningPanel').hidden=true;
  $('greeningSummary').textContent='';
  $('greeningDetails').textContent='';
  $('greeningBar').style.width='0%';
  window.resetAnalysisInfo?.();
  resetPlans();
  window.onGoogleAnalysisReset?.();
  if(roadLayer){satelliteMap.removeLayer(roadLayer);roadLayer=null;}
  if(roadList){roadList.replaceChildren();roadStatus.textContent='Yol verisi bekleniyor.';}
  $('roadDetails').textContent='Haritadaki bir yol kesimine tıklayın.';
  if(resultLayer){satelliteMap.removeLayer(resultLayer);resultLayer=null;}
  $('analyzeBtn').disabled=true;
  window.refreshLayerAvailability?.();
}
function clearArea(){setDrawing(false);resetResult();if(aoiLayer){satelliteMap.removeLayer(aoiLayer);aoiLayer=null}window.onAreaCleared?.();$('aoiLabel').textContent='Henüz alan seçilmedi';$('aoiDetail').textContent='Haritada bir alan seçin.';setMessage('Analiz için haritada bir alan seçin.','idle')}
function updateArea(){
  resetResult();
  const b=currentBox();
  if(!b)return;
  const detailed=withinPilot(b);
  const available=detailed || !offlinePilot;
  const coords=`${b.south.toFixed(5)}, ${b.west.toFixed(5)} - ${b.north.toFixed(5)}, ${b.east.toFixed(5)}`;
  $('aoiLabel').textContent=available?(detailed?'Yüksek çözünürlüklü analiz hazır':'Bölgesel analiz hazır'):'Çevrimiçi veri gerekli';
  $('aoiDetail').textContent=formatArea(b)+' | '+coords+(detailed?' | Konarı · 0,3 m SegFormer':' | ESA WorldCover 2021 · 10 m');
  $('analyzeBtn').disabled=!available;
  setMessage(!available?'Pilot dışı bölgesel veri için çevrimiçi haritaya geçin.':detailed?'Seçilen izinli ortofoto SegFormer ile analiz edilecek.':'Bu alan 2021 ESA WorldCover ile 10 m ölçekte incelenebilir. Yol/dikim noktası analizi yapılmaz.',available?'idle':'empty');
}
function setDrawing(on, mode='rectangle'){
  drawing=on;drawingMode=mode;dragStart=null;polygonVertices=[];
  if(polygonPreview){satelliteMap.removeLayer(polygonPreview);polygonPreview=null}
  $('polygonActions').hidden=!(on && mode==='polygon');
  $('drawArea').classList.toggle('active',on&&mode==='rectangle');
  $('drawPolygon').classList.toggle('active',on&&mode==='polygon');
  $('selectionMenuButton').classList.toggle('active',on);
  setIconLabel($('drawArea'),on&&mode==='rectangle'?'eraser':'square-dashed',on&&mode==='rectangle'?'Seçimi iptal et':'Dikdörtgen seçimi');
  satelliteMap.getContainer().style.cursor=on?'crosshair':'';
  if(on)satelliteMap.dragging.disable();else satelliteMap.dragging.enable();
  window.onDrawingChanged?.(on,mode);drawPolygonPreview();
}
satelliteMap.on('mousedown',e=>{if(!drawing||drawingMode!=='rectangle')return;dragStart=e.latlng;if(aoiLayer)satelliteMap.removeLayer(aoiLayer);aoiLayer=L.rectangle([dragStart,dragStart],{color:'#d37b2e',weight:2,fillOpacity:.08}).addTo(satelliteMap)});
satelliteMap.on('mousemove',e=>{if(drawing&&drawingMode==='rectangle'&&dragStart&&aoiLayer)aoiLayer.setBounds([dragStart,e.latlng])});
satelliteMap.on('mouseup',e=>{if(!drawing||drawingMode!=='rectangle'||!dragStart)return;aoiLayer.setBounds([dragStart,e.latlng]);setDrawing(false);if(aoiLayer.getBounds().getNorth()===aoiLayer.getBounds().getSouth()){clearArea();return}updateArea()});
satelliteMap.on('click',e=>{if(drawing&&drawingMode==='polygon'){polygonVertices.push(e.latlng);drawPolygonPreview()}});
document.addEventListener('keydown',e=>{if(e.key==='Escape')setDrawing(false)});
$('drawArea').addEventListener('click',()=>setDrawing(!drawing));
$('drawPolygon').addEventListener('click',()=>setDrawing(!(drawing&&drawingMode==='polygon'),'polygon'));
$('undoVertex').addEventListener('click',()=>{polygonVertices.pop();drawPolygonPreview()});
$('finishPolygon').addEventListener('click',finishPolygon);
$('cancelPolygon').addEventListener('click',()=>setDrawing(false));
$('clearArea').addEventListener('click',clearArea);
$('useView').addEventListener('click',()=>{if(window.googleViewActive)return;clearArea();aoiLayer=L.rectangle(satelliteMap.getBounds(),{color:'#d37b2e',weight:2,fillOpacity:.08}).addTo(satelliteMap);updateArea()});

// The layout follows the same city state used by the analysis, without changing its inputs.
const dashboard = document.querySelector('.dashboard');
let cityLayoutTimer = null, pendingSatelliteFit = null;
function fitProvinceForLayout(){
  if(!cityLayer)return;
  provinceMap.fitBounds((selectedLayer || cityLayer).getBounds(),{
    padding:selectedLayer?[10,10]:[6,6],animate:false
  });
}
function resizeDashboardMaps(){
  if(provinceMap.getContainer().clientWidth)provinceMap.invalidateSize({animate:false,debounceMoveend:true});
  if(dashboard.classList.contains('has-city') && satelliteMap.getContainer().clientWidth){
    satelliteMap.invalidateSize({animate:false,debounceMoveend:true});
  }
}
function fitSatelliteForLayout(bounds,options){
  satelliteMap.fitBounds(bounds,{...options,animate:false});
  if(cityLayoutTimer!==null)pendingSatelliteFit={bounds,options};
}
function setCityLayout(active){
  if(dashboard.classList.contains('has-city')===active)return;
  clearTimeout(cityLayoutTimer);
  pendingSatelliteFit=null;
  dashboard.classList.toggle('has-city',active);
  resizeDashboardMaps();
  const animate=matchMedia('(min-width:1041px)').matches && !matchMedia('(prefers-reduced-motion:reduce)').matches;
  cityLayoutTimer=setTimeout(()=>{
    cityLayoutTimer=null;
    resizeDashboardMaps();
    fitProvinceForLayout();
    if(active && window.googleViewActive && typeof googleMapInstance!=='undefined' && googleMapInstance){
      const center=googleMapInstance.getCenter();
      google.maps.event.trigger(googleMapInstance,'resize');
      if(center)googleMapInstance.setCenter(center);
    }
    if(active && pendingSatelliteFit){
      const {bounds,options}=pendingSatelliteFit;
      satelliteMap.fitBounds(bounds,{...options,animate:false});
      window.googleViewActive && syncGoogleFromLeaflet();
    }
    pendingSatelliteFit=null;
  },animate?550:0);
}
if(typeof ResizeObserver!=='undefined'){
  const mapResizeObserver=new ResizeObserver(entries=>{
    resizeDashboardMaps();
    if(cityLayoutTimer===null && entries.some(entry=>entry.target===provinceMap.getContainer()))fitProvinceForLayout();
  });
  mapResizeObserver.observe(provinceMap.getContainer());
  mapResizeObserver.observe(satelliteMap.getContainer());
}
// Do not override a user-selected viewport or area during the opening animation.
for(const type of ['pointerdown','wheel','keydown']){
  document.querySelector('.map-frame').addEventListener(type,()=>{pendingSatelliteFit=null},{capture:true,passive:true});
}

function chooseCity(code,skipSatellite=false){if(!code){$('resetCity').click();return}if(!cityFeatures.has(code))return;pendingSatelliteFit=null;clearArea();if(selectedLayer)selectedLayer.setStyle({color:'#7aa98b',weight:1,fillColor:'#b6d6bd',fillOpacity:.72});selectedLayer=cityFeatures.get(code)||null;if(!selectedLayer)return;selectedLayer.setStyle({color:'#1e7046',weight:2.5,fillColor:'#5aaf79',fillOpacity:.82});selectedLayer.bringToFront();setCityLayout(true);fitProvinceForLayout();if(!skipSatellite)fitSatelliteForLayout(selectedLayer.getBounds(),{padding:[28,28],maxZoom:10});$('cityList').value=code;$('mapTitle').textContent=trName(code);$('mapSub').textContent=code==='TR-78'?'Konarı pilotunda ayrıntılı, diğer alanlarda 10 m bölgesel analiz yapılabilir.':'Bu ilde 10 m ESA WorldCover 2021 bölgesel analizi yapılabilir.';setMessage(code==='TR-78'?'Pilot alanına git düğmesini kullanın.':'Haritadan alan seçip bölgesel arazi örtüsünü inceleyebilirsiniz.','idle');window.dispatchEvent(new CustomEvent('provincechange',{detail:{code,name:trName(code)}}))}
$('resetCity').addEventListener('click',()=>{pendingSatelliteFit=null;clearArea();if(selectedLayer){selectedLayer.setStyle({color:'#7aa98b',weight:1,fillColor:'#b6d6bd',fillOpacity:.72});selectedLayer=null}$('cityList').value='';$('citySearch').value='';for(const option of $('cityList').options)option.hidden=false;satelliteMap.setView([40,34],6,{animate:false});setCityLayout(false);fitProvinceForLayout();$('mapTitle').textContent='Konum seçin';$('mapSub').textContent='İl seçin veya Karabük pilotuna gidin.';window.dispatchEvent(new CustomEvent('provincechange',{detail:{code:''}}))});
$('cityList').addEventListener('change',e=>chooseCity(e.target.value));
$('citySearch').addEventListener('input',e=>{const q=fold(e.target.value.trim());for(const option of $('cityList').options){if(option.value)option.hidden=!!q&&!fold(option.textContent).includes(q)}const first=[...$('cityList').options].find(o=>o.value&&!o.hidden);if(q&&first&&[...$('cityList').options].filter(o=>o.value&&!o.hidden).length===1)chooseCity(first.value)});
$('goPilot').addEventListener('click',()=>{if(!pilot)return;chooseCity('TR-78',true);satelliteMap.stop();fitSatelliteForLayout(boundsFrom(pilot.bounds),{padding:[40,40],maxZoom:18});satelliteMap.invalidateSize()});

function renderLandCover(data) {
  const regional=data.mode==='regional_10m';
  $('treeMetric').closest('.metric').querySelector('span').textContent=regional?'Ağaç örtüsü (10 m)':'Ağaç sınıfı';
  $('roadMetric').closest('.metric').querySelector('span').textContent=regional?'Yapılaşmış alan (10 m)':'Yol sınıfı';
  $('roadPanel').hidden=regional;
  $('planningPanel').hidden=regional;
  let summary=$('regionalSummary');
  if(!summary){
    summary=document.createElement('p');
    summary.id='regionalSummary';
    summary.className='source-note';
    document.querySelector('.metrics').after(summary);
  }
  summary.hidden=!regional;
  if(regional){
    summary.textContent=Object.values(data.land_cover)
      .filter(item=>item.pixels>0)
      .sort((a,b)=>b.pixels-a.pixels)
      .map(item=>`${item.name} %${item.percent_of_valid.toFixed(1)}`).join(' · ');
  }
  $('legend').replaceChildren();
  const palette=regional?{
    'Ağaç':'#006400','Çalılık':'#ffbb22','Otlak':'#ffff4c','Tarım':'#f096ff',
    'Yapılaşmış':'#fa0000','Çıplak zemin':'#b4b4b4','Kar/buz':'#f0f0f0',
    'Su':'#0064c8','Sulak alan':'#0096a0','Mangrov':'#00cf75','Yosun/liken':'#fae6a0'
  }:Object.fromEntries(Object.entries(colors).filter(([name])=>name!=='Background').map(([name,color])=>[classNames[name],color]));
  for(const [name,color] of Object.entries(palette)){
    const item=document.createElement('span'), swatch=document.createElement('i');
    swatch.style.background=color;
    if(color==='#ffffff')swatch.style.border='1px solid #888';
    item.append(swatch,document.createTextNode(name));
    $('legend').append(item);
  }
}
function renderGreening(data) {
  const panel=$('greeningPanel'), p=data.greening_priority;
  panel.hidden=false;
  if(!p){
    $('greeningSummary').textContent='Öncelik hesabı bu sunucuda bulunmuyor.';
    $('greeningBar').style.width='0%';
    $('greeningDetails').textContent='Eski backend çalışıyor. Güncel sürümü run.bat ile açıp yeni açılan portta analizi tekrarlayın.';
    return;
  }
  $('greeningSummary').textContent=p.score===null?'Öncelik puanı uygulanmadı':`Öncelik: ${p.level} · ${p.score.toFixed(1)}/100`;
  $('greeningBar').style.width=`${p.score??0}%`;
  $('greeningDetails').textContent='Bu puan kesin gölge, sıcaklık veya dikim uygunluğu ölçümü değildir.';
}
async function startAnalysis(){
  const b=currentBox();
  if(!b || (offlinePilot && !withinPilot(b)))return;
  const detailed=withinPilot(b);
  resetResult();
  const mine=requestNumber;
  activeController=new AbortController();
  $('analyzeBtn').disabled=true;
  setIconLabel($('analyzeBtn'),'loader-circle','Analiz ediliyor…',true);
  setMessage(detailed?'İzinli ortofoto kırpılıyor ve SegFormer çalışıyor…':'ESA WorldCover 2021 sınıflaması getiriliyor…','loading');
  try{
    const response=await fetch(detailed?'/api/analyses':'/api/regional-analyses',{
      method:'POST',headers:{'Content-Type':'application/json'},
      body:JSON.stringify(detailed?{bbox:b,source_id:pilot.source_id,geometry:currentGeometry()}:
        currentGeometry()?{bbox:b,geometry:currentGeometry()}:b),
      signal:activeController.signal
    });
    const data=await response.json();
    if(mine!==requestNumber)return;
    if(!response.ok)throw new Error(response.status===404 && !detailed
      ? 'Bu porttaki sunucu bölgesel analiz API’sini içermiyor. run.bat ile güncel uygulamayı açın.'
      : data.detail||`HTTP ${response.status}`);
    resultLayer=L.imageOverlay(data.overlay_url,boundsFrom(data.bounds),{
      opacity:Number($('opacity').value)/100,interactive:false
    });
    if($('showOverlay').checked)resultLayer.addTo(satelliteMap);
    window.refreshLayerAvailability?.();
    satelliteMap.fitBounds(boundsFrom(data.bounds),{padding:[25,25],maxZoom:20});
    renderLandCover(data);
    renderGreening(data);
    window.renderGreeningCard?.(data);
    $('treeMetric').textContent=data.classes.Tree.percent_of_valid.toFixed(1)+'%';
    $('roadMetric').textContent=(detailed?data.classes.Road:data.classes.BuiltUp).percent_of_valid.toFixed(1)+'%';
    $('coverageMetric').textContent=data.coverage_percent.toFixed(1)+'%';
    $('timeMetric').textContent=data.seconds_total.toFixed(1)+' sn';
    $('resultSource').textContent=detailed
      ?`Analiz edilen görüntü: OpenAerialMap / OIN · ${data.source_date.slice(0,10)} · ${data.source_license} · ${data.width}×${data.height} piksel. Google uydu yalnızca harita altlığıdır.`
      :`Bölgesel veri: © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium · CC BY 4.0 · 10 m · ${data.width}×${data.height} piksel. Bu istekte yerel SegFormer çalışmadı. Google uydu yalnızca harita altlığıdır.`;
    $('resultTechnical').textContent=detailed?`İşlemci: ${data.device.toUpperCase()} · Model revizyonu: ${data.model_revision.slice(0,8)}`:'Bölgesel veri modu; yerel model çalıştırılmadı.';
    $('resultBody').hidden=false;
    window.onGoogleAnalysisReady?.(data);
    setMessage(detailed?'Gerçek ortofoto analizi tamamlandı. Renkli katmanı inceleyin.':'Bölgesel 10 m sınıflama gösteriliyor. Bu sonuç kaldırım, gölge veya dikim yeri ölçmez.','success');
    if(detailed){await loadRoads(data,mine);await loadPlans(data,mine)}
  }catch(error){
    if(error.name==='AbortError'||mine!==requestNumber)return;
    setMessage('Analiz yapılamadı: '+error.message,'error');
  }finally{
    if(mine===requestNumber){activeController=null;$('analyzeBtn').disabled=false;setIconLabel($('analyzeBtn'),'scan-search','Analiz et')}
  }
}
$('analyzeBtn').addEventListener('click',startAnalysis);
$('opacity').addEventListener('input',e=>{const value=Number(e.target.value);$('opacityValue').textContent=value+'%';if(resultLayer)resultLayer.setOpacity(value/100)});
$('showOverlay').addEventListener('change',e=>{if(!resultLayer)return;if(e.target.checked)resultLayer.addTo(satelliteMap);else satelliteMap.removeLayer(resultLayer)});

async function init(){try{const [provinces,pilotData,health]=await Promise.all([fetch('/api/provinces').then(r=>r.json()),fetch('/api/pilot').then(r=>r.json()),fetch('/api/health').then(r=>r.json())]);if(provinces.features.length!==81)throw new Error('81 il verisi eksik');pilot=pilotData;$('modelBadge').textContent=health.model_ready?(health.cuda_available?'AI hazır · GPU':'AI hazır · CPU'):'Model dosyası eksik';$('modelBadge').classList.add(health.model_ready?'ready':'error');cityLayer=L.geoJSON(provinces,{style:{color:'#7aa98b',weight:1,fillColor:'#b6d6bd',fillOpacity:.72},onEachFeature:(feature,layer)=>{const code=feature.properties.shapeISO;cityFeatures.set(code,layer);layer.bindTooltip(trName(code));layer.on('mouseover',()=>{if(layer!==selectedLayer)layer.setStyle({fillColor:'#7cc794'})});layer.on('mouseout',()=>{if(layer!==selectedLayer)cityLayer.resetStyle(layer)});layer.on('click',()=>chooseCity(code))}}).addTo(provinceMap);provinceMap.fitBounds(cityLayer.getBounds(),{padding:[6,6]});for(let code=1;code<=81;code++){const id='TR-'+String(code).padStart(2,'0');const option=document.createElement('option');option.value=id;option.textContent=trName(id);$('cityList').append(option)}const bounds=boundsFrom(pilot.bounds);previewLayer=L.imageOverlay(pilot.preview_url,bounds,{opacity:1,interactive:false}).addTo(satelliteMap);previewLayer.bringToFront();$('mapSub').textContent='İstediğiniz yerde alan seçin; ayrıntı düzeyi veri kaynağına bağlıdır.';setTimeout(()=>{resizeDashboardMaps();if(cityLayoutTimer===null)fitProvinceForLayout()},150)}catch(error){$('modelBadge').textContent='Veri yüklenemedi';$('modelBadge').classList.add('error');$('cityEmptyMessage').textContent='Harita verileri yüklenemedi: '+error.message;setMessage('Harita verileri yüklenemedi: '+error.message,'error')}}
for(const [name,color] of Object.entries(colors)){
  if(name==='Background')continue;
  const item=document.createElement('span');
  const swatch=document.createElement('i');
  swatch.style.background=color;
  if(name==='Road')swatch.style.border='1px solid #888';
  item.append(swatch,document.createTextNode(classNames[name]));
  $('legend').append(item);
}
init();


