const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

test('Google satellite keeps the selected AOI and displays only licensed analysis products', async () => {
  const elements = new Map();
  function element(id) {
    if (!elements.has(id)) elements.set(id, {
      hidden:false, checked:true, value:'60', listeners:{}, classList:{add(){},remove(){},toggle(){}},
      addEventListener(event,callback){this.listeners[event]=callback},
      before(){}, replaceChildren(...children){this.textContent=children.join('')}, append(){}, setAttribute(){},
      closest(){return element('frame')}
    });
    return elements.get(id);
  }
  const overlays = [], lines = [], circles = [], polygons = [], maps = [];
  class Bounds {
    constructor(a,b) {this.south=Math.min(a.lat(),b.lat());this.north=Math.max(a.lat(),b.lat());
      this.west=Math.min(a.lng(),b.lng());this.east=Math.max(a.lng(),b.lng())}
    getNorthEast(){return {lat:()=>this.north,lng:()=>this.east}}
    getSouthWest(){return {lat:()=>this.south,lng:()=>this.west}}
    extend({lat,lng}){this.north=Math.max(this.north??lat,lat);this.south=Math.min(this.south??lat,lat);
      this.east=Math.max(this.east??lng,lng);this.west=Math.min(this.west??lng,lng)}
  }
  class FakeMap {
    constructor(container,options){this.options=options;this.listeners={};this.center=options.center;this.zoom=options.zoom;maps.push(this)}
    addListener(event,callback){this.listeners[event]=callback}
    setOptions(options){this.options={...this.options,...options}}
    getCenter(){return {lat:()=>this.center.lat,lng:()=>this.center.lng}}
    getZoom(){return this.zoom}
    setCenter(center){this.center=center}
    setZoom(zoom){this.zoom=zoom}
    setMapTypeId(type){this.type=type}
    fitBounds(bounds){this.fitted=bounds}
    getBounds(){return {getSouthWest:()=>({lat:()=>41.231,lng:()=>32.777}),
      getNorthEast:()=>({lat:()=>41.233,lng:()=>32.780})}}
  }
  class Shape {
    constructor(options){this.options=options;this.map=options.map}
    setMap(map){this.map=map}
    addListener(event,callback){this[event]=callback}
  }
  class GroundOverlay extends Shape {
    constructor(url,bounds,options){super(options);this.url=url;this.bounds=bounds;overlays.push(this)}
    setOpacity(value){this.opacity=value}
  }
  class Polyline extends Shape {constructor(options){super(options);lines.push(this)}}
  class Circle extends Shape {constructor(options){super(options);circles.push(this)}}
  class Rectangle extends Shape {setBounds(bounds){this.bounds=bounds}}
  class Polygon extends Shape {constructor(options){super(options);polygons.push(this)}}
  const google = {maps:{Map:FakeMap,GroundOverlay,Polyline,Circle,Rectangle,Polygon,LatLngBounds:Bounds}};
  const satelliteMap = {on(){},getCenter(){return {lat:41.232,lng:32.779}},getZoom(){return 18},
    hasLayer(){return false},removeLayer(){},setView(){},invalidateSize(){}};
  let selected=null;
  const context = {
    window:{google,googleViewActive:false},google,satelliteMap,offlinePilot:false,
    osmLayer:{addTo(){}},oamLayer:{addTo(){}},roadColors:{high:'#c00'},
    $:element,document:{createElement:()=>element('newButton'),createTextNode:text=>text,
      head:{append(){}}},fetch:async()=>({ok:true,json:async()=>({enabled:true,api_key:'demo-test'})}),
    setTimeout,clearTimeout,console,
    drawing:false,drawingMode:'rectangle',polygonVertices:[],
    drawPolygonPreview:()=>{},currentGeometry:()=>null,
    setDrawing:on=>{context.drawing=on},
    L:{latLng:(lat,lng)=>({lat,lng}),rectangle:bounds=>({bounds,getBounds(){return this.bounds},addTo(){return this}})},
    updateArea:()=>{selected=context.aoiLayer.bounds},
    showRoadDetail:()=>{},cityFeatures:new Map(),chooseCity:()=>{},aoiLayer:null
  };
  vm.createContext(context);
  vm.runInContext(fs.readFileSync(path.join(__dirname,'../frontend/google_map.js'),'utf8'),context);
  await context.showGoogleMap('satellite');
  assert.equal(context.window.googleViewActive,true);
  assert.equal(maps[0].options.mapTypeId,'satellite');

  // A drag on the Google surface selects coordinates without switching maps.
  context.drawing=true;
  const ll=(lat,lng)=>({lat:()=>lat,lng:()=>lng});
  maps[0].listeners.mousedown({latLng:ll(41.231,32.777)});
  maps[0].listeners.mousemove({latLng:ll(41.233,32.780)});
  maps[0].listeners.mouseup({latLng:ll(41.233,32.780)});
  assert.equal(context.window.googleViewActive,true);
  assert.equal(selected[0][0],41.231);
  assert.equal(selected[1][1],32.780);

  const result={bounds:[32.777,41.231,32.780,41.233],
    rgb_url:'/api/analyses/abc/rgb.png',mask_url:'/api/analyses/abc/mask.png'};
  context.window.onGoogleAnalysisReady(result);
  assert.deepEqual(overlays.map(o=>o.url),[result.rgb_url,result.mask_url]);
  assert.equal(overlays[0].map,maps[0]);
  assert.equal(overlays[1].options.opacity,.6);
  assert.equal(context.window.googleViewActive,true);

  context.window.onGoogleRoadsReady({features:[{geometry:{type:'LineString',coordinates:[[32.777,41.231],[32.780,41.233]]},
    properties:{priority_band:'high'}}]});
  context.window.onGooglePlansReady({plans:{maximum_shade:{points:[{coordinates:[32.778,41.232],scenario_crown_radius_m:5}]}}},'maximum_shade');
  assert.equal(lines.at(-1).map,maps[0]);
  assert.equal(circles.at(-1).map,maps[0]);
  element('opacity').value='25';element('opacity').listeners.input();
  assert.equal(overlays.at(-1).opacity,.25);
  element('showOverlay').checked=false;element('showOverlay').listeners.change();
  assert.equal(overlays.at(-1).map,null);
  assert.match(element('googleMapNote').textContent,/AI maskesi gösteriliyor/);
  context.window.onGoogleAnalysisReset();
  assert.match(element('googleMapNote').textContent,/Yeni alan seçin/);
  assert.doesNotMatch(element('googleMapNote').textContent,/AI maskesi gösteriliyor/);
  assert.equal(overlays.at(-2).map,null);
  assert.equal(lines.at(-1).map,null);
  assert.equal(circles.at(-1).map,null);

  // A regional result must also be cleared without leaving its old status text.
  context.window.onGoogleAnalysisReady({...result,mode:'regional_10m',rgb_url:null});
  assert.match(element('googleMapNote').textContent,/sınıflama gösteriliyor/);
  context.window.onGoogleAnalysisReset();
  assert.doesNotMatch(element('googleMapNote').textContent,/sınıflama gösteriliyor/);
  assert.match(element('googleMapNote').textContent,/Yeni alan seçin/);

  // Google clicks feed the same shared vertex list; a completed AOI renders as a polygon.
  context.drawing=true;context.drawingMode='polygon';
  maps[0].listeners.click({latLng:ll(41.231,32.777)});
  maps[0].listeners.click({latLng:ll(41.232,32.778)});
  maps[0].listeners.click({latLng:ll(41.231,32.779)});
  assert.equal(context.polygonVertices.length,3);
  context.currentGeometry=()=>({type:'Polygon',coordinates:[[[32.777,41.231],[32.778,41.232],[32.779,41.231],[32.777,41.231]]]});
  context.window.syncAreaToGoogle();
  assert.equal(polygons.at(-1).options.paths.length,3);
  assert.equal(polygons.at(-1).map,maps[0]);
});
