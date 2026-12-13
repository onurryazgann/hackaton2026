const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

test('resetResult clears previous analysis content, not static methodology', () => {
  const app = fs.readFileSync(path.join(__dirname,'../frontend/app.js'),'utf8');
  const info = fs.readFileSync(path.join(__dirname,'../frontend/info_ui.js'),'utf8');
  const nodes = new Map();
  function element(id) {
    if(!nodes.has(id))nodes.set(id,{
      textContent:'old analysis',hidden:false,disabled:false,style:{width:'75%'},
      children:['old'],replaceChildren(){this.children=[];}
    });
    return nodes.get(id);
  }
  const modeLine=element('analysisModeLine'),grid=element('greeningGrid'),
    comparison=element('greeningComparison'),greeningReason=element('greeningReason');
  const method=element('staticMethod');
  method.textContent='Scientific source and limitations';
  const popover={classList:{remove(name){if(name==='is-open')popover.open=false;}},
    open:true,expanded:'true',querySelector(){return {setAttribute(name,value){if(name==='aria-expanded')popover.expanded=value;}}}};
  const calls=[], removed=[];
  const context={
    $:element,modeLine,grid,comparison,greeningReason,
    document:{querySelectorAll(){return [popover];}},
    window:{onGoogleAnalysisReset(){calls.push('google');},refreshLayerAvailability(){calls.push('layers');}},
    abortOld(){calls.push('abort');},resetPlans(){calls.push('plans');},setIconLabel(){},
    roadLayer:{id:'road'},resultLayer:{id:'result'},roadList:element('roadList'),roadStatus:element('roadStatus'),
    satelliteMap:{removeLayer(layer){removed.push(layer.id);}}
  };
  vm.createContext(context);
  // Execute the real production functions with small DOM/map doubles.
  function section(source,start,end){
    const a=source.indexOf(start),b=source.indexOf(end,a);
    assert.ok(a>=0 && b>a);
    return source.slice(a,b);
  }
  vm.runInContext(section(info,'function closeInfo(holder)',"document.addEventListener('keydown'"),context);
  vm.runInContext(section(info,'window.resetAnalysisInfo = function','window.renderGreeningCard = function'),context);
  vm.runInContext(section(app,'function resetResult(){','function clearArea(){'),context);
  context.resetResult();
  for(const id of ['analysisModeLine','resultTechnical','resultSource','regionalSummary','greeningReason','greeningSummary','greeningDetails']){
    assert.equal(element(id).textContent,'',id);
  }
  for(const id of ['resultBody','analysisModeLine','regionalSummary','greeningPanel'])assert.equal(element(id).hidden,true,id);
  for(const id of ['treeMetric','roadMetric','coverageMetric','timeMetric'])assert.equal(element(id).textContent,'—',id);
  assert.equal(element('greeningBar').style.width,'0%');
  assert.equal(element('roadDetails').textContent,'Haritadaki bir yol kesimine tıklayın.');
  assert.equal(grid.children.length,0);
  assert.equal(comparison.children.length,0);
  assert.equal(popover.open,false);
  assert.equal(popover.expanded,'false');
  assert.equal(method.textContent,'Scientific source and limitations');
  assert.equal(element('analyzeBtn').disabled,true);
  assert.deepEqual(calls,['abort','plans','google','layers']);
  assert.deepEqual(removed,['road','result']);
  // Repeated resets are safe even after layers have already been removed.
  context.resetResult();
  assert.deepEqual(removed,['road','result']);
});
