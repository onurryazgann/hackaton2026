const roadColors = {high:'#cb4d3b',medium:'#e69a2d',low:'#398e63',unknown:'#879399'};

function showRoadDetail(feature){
  const p=feature.properties;
  const score=p.priority_score===null?'belirsiz':`${p.priority_score}/100`;
  const tree=p.tree_percent_valid===null?'bilinmiyor':`%${p.tree_percent_valid}`;
  const geometry=p.geometry_evidence==='mapped foot route'?'OSM üzerinde yaya yolu':'Yol ekseni; kaldırım doğrulanmadı';
  $('roadDetails').textContent=`OSM ${p.osm_way_id} · ${p.highway} · ${p.length_m} m · yolun iki yanında ${p.buffer_m} m tampon · ağaç sınıfı ${tree} · geçerli alan %${p.coverage_percent} · bağlı açık kesim ${p.connected_gap_m??'bilinmiyor'} m · öncelik ${score}. ${p.reason}. ${geometry}. Saha incelemesi gerekir.`;
}

async function loadRoads(data,mine){
  $('roadList').replaceChildren();
  $('roadDetails').textContent='Haritadaki bir yol kesimine tıklayın.';
  if(!data.roads_url){$('roadStatus').textContent='Bu görüntü için OSM yol verisi kullanılamıyor.';return}
  try{
    const response=await fetch(data.roads_url,{signal:activeController.signal});
    if(!response.ok)throw new Error(`HTTP ${response.status}`);
    const roads=await response.json();
    if(mine!==requestNumber)return;
    const features=roads.features;
    window.onGoogleRoadsReady?.(roads);
    $('roadStatus').textContent=features.length?`${features.length} gerçek OSM yol kesimi · 10 m metrik tampon · %60 asgari geçerli alan. Skor, kalibre edilmemiş ihtiyaç göstergesidir.`:'Bu seçili görüntü alanında OSM yol geometrisi yok.';
    if(!features.length)return;
    roadLayer=L.geoJSON(roads,{style:f=>({color:roadColors[f.properties.priority_band],weight:5,opacity:.95}),
      onEachFeature:(feature,layer)=>{
        const p=feature.properties;
        layer.bindTooltip(`OSM ${p.osm_way_id}: ${p.priority_score===null?'veri yok':p.priority_score+'/100'}`);
        layer.on('click',()=>showRoadDetail(feature));
      }});
    window.refreshLayerAvailability?.();
    if($('showRoads').checked)roadLayer.addTo(satelliteMap);
    const ordered=[...features].sort((a,b)=>(b.properties.priority_score??-1)-(a.properties.priority_score??-1));
    for(const feature of ordered.slice(0,8)){
      const p=feature.properties;
      const button=document.createElement('button');
      button.type='button';button.textContent=`${p.length_m} m · ${p.priority_score===null?'veri yok':p.priority_score+'/100'}`;
      button.addEventListener('click',()=>{showRoadDetail(feature);if(window.googleViewActive)window.focusGoogleRoad?.(feature);else satelliteMap.fitBounds(L.geoJSON(feature).getBounds(),{padding:[40,40],maxZoom:19})});
      $('roadList').append(button);
    }
  }catch(error){if(mine===requestNumber&&error.name!=='AbortError')$('roadStatus').textContent='Yol katmanı yüklenemedi: '+error.message}
}

$('showRoads').addEventListener('change',e=>{
  if(!roadLayer)return;
  if(e.target.checked)roadLayer.addTo(satelliteMap);
  else satelliteMap.removeLayer(roadLayer);
});
