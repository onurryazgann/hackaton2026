let planLayer = null;
let planData = null;
let planAnalysisId = null;
let planStrategy = 'maximum_shade';
let planRequest = 0;
let planTimer = null;

function resetPlans() {
  planRequest++;
  clearTimeout(planTimer);
  planAnalysisId = null;
  planData = null;
  window.onGooglePlansReady?.(null, null);
  if (planLayer) { satelliteMap.removeLayer(planLayer); planLayer = null; }
  $('planCards').replaceChildren();
  $('speciesList').replaceChildren();
  $('planStatus').textContent = 'Analizden sonra planlar hesaplanacak.';
}

function renderPlans() {
  if (planLayer) satelliteMap.removeLayer(planLayer);
  planLayer = L.layerGroup();
  if (!planData) return;
  const plans = planData.plans;
  $('planCards').replaceChildren();
  for (const [key, title] of [['maximum_shade','Azami gölge'],['balanced_sustainability','Dengeli sürdürülebilirlik']]) {
    const p = plans[key], card = document.createElement('div');
    card.className = 'plan-card';
    const heading = document.createElement('strong'); heading.textContent = title;
    const summary = document.createElement('p');
    summary.textContent = `${p.selected_count} / ${planData.inputs.intervention_count} aday • ${p.unique_road_corridor_crown_m2.toFixed(1)} m² yol koridorunda varsayımsal taç • ${p.unique_paved_proxy_catchment_m2.toFixed(1)} m² eşsiz sert yüzey vekili • ${p.potential_runoff_litres.toFixed(1)} L yönlendirilebilir akış potansiyeli`;
    card.append(heading,summary); $('planCards').append(card);
  }
  $('shadeStrategy').classList.toggle('selected',planStrategy==='maximum_shade');
  $('balancedStrategy').classList.toggle('selected',planStrategy==='balanced_sustainability');
  const color=planStrategy==='maximum_shade'?'#f0a22c':'#269e8f';
  for (const [i,p] of plans[planStrategy].points.entries()) {
    const point=[p.coordinates[1],p.coordinates[0]];
    L.circle(point,{radius:p.scenario_crown_radius_m,color,fillColor:color,fillOpacity:.18,weight:2}).addTo(planLayer);
    L.circleMarker(point,{radius:5,color:'#fff',weight:1,fillColor:color,fillOpacity:1})
      .bindPopup(`${i+1}. koşullu aday<br>${p.species_alternative}<br>Yol kesimi: ${p.segment_id}<br>Saha onayı gerekli`).addTo(planLayer);
  }
  if ($('showPlans').checked) planLayer.addTo(satelliteMap);
  window.refreshLayerAvailability?.();
  window.onGooglePlansReady?.(planData, planStrategy);
  $('speciesList').replaceChildren();
  const heading = document.createElement('h4'); heading.textContent='Türkiye’de doğal yayılışı olan koşullu tür alternatifleri';
  $('speciesList').append(heading);
  for (const species of planData.species_alternatives) {
    const item=document.createElement('div');
    item.className='species-item';
    const label=document.createElement('strong'); label.textContent=`${species.turkish_name} (${species.scientific_name})`;
    const note=document.createElement('span');note.textContent=species.karabuk_status;
    item.append(label,note);
    for (const [i,url] of species.sources.entries()) {
      const link=document.createElement('a');link.href=url;link.target='_blank';link.rel='noopener noreferrer';
      link.textContent=i?'OGM bölgesel raporu':'Kew POWO yayılışı';item.append(link);
    }
    $('speciesList').append(item);
  }
}

async function loadPlans(analysis, mine) {
  planAnalysisId = analysis.id;
  await updatePlans(mine);
}

async function updatePlans(mine=requestNumber) {
  if (!planAnalysisId) return;
  const seq=++planRequest;
  const body={rainfall_mm:Number($('rainfall').value),runoff_coefficient:Number($('runoff').value),intervention_count:Number($('interventions').value)};
  if (!Number.isFinite(body.rainfall_mm)||body.rainfall_mm<0||body.rainfall_mm>200||
      !Number.isFinite(body.runoff_coefficient)||body.runoff_coefficient<0||body.runoff_coefficient>1||
      !Number.isInteger(body.intervention_count)||body.intervention_count<1||body.intervention_count>10) {
    $('planStatus').textContent='Giriş aralıkları: yağış 0–200 mm, katsayı 0–1, adet 1–10.';return;
  }
  $('planStatus').textContent='Plan adayları hesaplanıyor…';
  try {
    const response=await fetch(`/api/analyses/${planAnalysisId}/plans`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
    const data=await response.json();
    if (seq!==planRequest||mine!==requestNumber)return;
    if(!response.ok)throw new Error(data.detail||`HTTP ${response.status}`);
    planData=data;
    $('planStatus').textContent=data.status==='no_candidates'?'Bu alanda yol yakınında açık görünümlü aday piksel bulunmadı. Daha geniş bir pilot alanı seçin.':`${data.candidate_count} görsel aday tarandı; iki plan aynı adet sınırıyla hesaplandı. Etki ölçümü değil, senaryo.`;
    renderPlans();
  } catch(error) {
    if(seq!==planRequest||mine!==requestNumber)return;
    $('planStatus').textContent='Plan hesaplanamadı: '+error.message;
  }
}

for(const id of ['rainfall','runoff','interventions']) $(id).addEventListener('input',()=>{
  clearTimeout(planTimer);planTimer=setTimeout(()=>updatePlans(),350);
});
for(const [id,strategy] of [['shadeStrategy','maximum_shade'],['balancedStrategy','balanced_sustainability']])
  $(id).addEventListener('click',()=>{planStrategy=strategy;renderPlans()});
$('showPlans').addEventListener('change',()=>{
  if (!planLayer)return;
  if($('showPlans').checked)planLayer.addTo(satelliteMap);else satelliteMap.removeLayer(planLayer);
});
