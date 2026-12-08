import {sources, brain, organs, routes} from './data.js';
import {loadAtlasLabels} from '../atlas-label-runs.js';
import {arrowSteps, voxelLabel} from '../section-coordinates.js';
const $=id=>document.getElementById(id);
const frame=$('brain-frame');
const brainLoad=$('brain-load');
function loadBrain(){
  frame.hidden=false;frame.src=frame.dataset.src;
}
function openBrainSurface(){
  if(frame.hasAttribute('src'))return;
  // Other anatomy views do not need the full brain. On compact and touch views, wait for an explicit load.
  if(brainLoad&&(matchMedia('(max-width: 800px)').matches||matchMedia('(pointer: coarse)').matches)){
    $('loading-text').hidden=true;$('brain-ask').hidden=false;$('brain-start').classList.add('asking');
  }else loadBrain();
}
brainLoad?.addEventListener('click',()=>{
  $('brain-start').classList.remove('asking');$('brain-ask').hidden=true;$('loading-text').hidden=false;
  loadBrain();frame.focus();
});
const stemKeys=['pag','pbn','medulla36','medulla','medulla38'];
const tissueKeys=['spindle','receptors','cord','corticospinal','enteric'];
const first={brain:'medial',stem:'medulla',body:'all',plate:'spindle'};
const prefs={...first};
let current='brain',landmark='medial',routeId='',stepIndex=0,bodyPromise,rotation=false;
const onlineAtlas='https://eliminatenoise.github.io/Interoceptomics/atlas/backslash/';
let onlineSelection;
if(['127.0.0.1','localhost','[::1]'].includes(location.hostname)){
  onlineSelection=document.createElement('a');
  onlineSelection.textContent='Open this selection online';
  onlineSelection.rel='noreferrer';
  document.querySelector('header nav').append(onlineSelection);
}
function sourceLink(parent,link){
  const anchor=document.createElement('a');anchor.href=link[1];anchor.textContent=link[0];
  parent.replaceChildren(anchor);
}
function brainCmd(cmd){
  frame.contentWindow.postMessage({type:'brain-command',command:cmd},location.origin);
}
function snapBrain(){
  const [,view,selection]=brain[prefs.brain];
  const isolate=prefs.brain==='vpl';
  brainCmd({view,selection,role:'all',reset:true,isolate,focus:isolate});
}
let brainReady=false,cut=false,cutIndex=1;
function readyBrain(){
  $('brain-start').hidden=true;
  if(!brainReady){brainReady=true;snapBrain();}
}
window.addEventListener('message',e=>{
  if(e.origin!==location.origin||e.source!==frame.contentWindow)return;
  if(e.data?.type==='brain-ready'||e.data?.type==='brain-state')readyBrain();
  if(e.data?.type==='brain-error'){$('brain-start').hidden=false;$('loading-text').textContent='Reference render · interactive graphics unavailable';}
});
frame.addEventListener('load',()=>{
  if(frame.contentDocument?.body?.dataset.ready==='1'||frame.contentWindow.renderMetrics)readyBrain();
});
// A direct surface link can start independently of the pathway and section metadata.
const opening=new URLSearchParams(location.hash.slice(1));
if(!location.hash||(opening.get('scene')==='brain'&&!opening.has('cut'))){
  const savedLandmark=opening.get('landmark');
  if(Object.hasOwn(brain,savedLandmark))prefs.brain=savedLandmark;
  openBrainSurface();
}
async function fetchMetadata(url,cache='default'){
  const response=await fetch(url,{cache});
  if(!response.ok)throw new Error('Atlas metadata request failed');
  return response.json();
}
function readMetadata(url){
  return fetchMetadata(url).catch(()=>fetchMetadata(url,'reload')).catch(()=>null);
}
let plates,locations={},viewRequest=0;
const platesReady=readMetadata('plates.json').then(index=>plates=index);
const plateStatus=document.createElement('p');
plateStatus.className='source';
plateStatus.setAttribute('role','status');
plateStatus.hidden=true;
$('view-title').before(plateStatus);
readMetadata('../assets/atlas-region-locations.json').then(index=>{
  locations=index?.regions??{};
  if(current==='brain'&&!cut)setNativePoint(locations[brain[landmark][2]]?.left);
});
let cuts, cutsPending=false, cutsFailed=false;
const sectionIndexHash='cddd03b2d6fbcd0bb2edaa543a095f262a261b4d4b78c58f517917e5e06b970a';

async function hashBytes(bytes){
  const digest=new Uint8Array(await crypto.subtle.digest('SHA-256',bytes));
  return Array.from(digest,n=>n.toString(16).padStart(2,'0')).join('');
}

function showBrainModes(){
  $('brain-modes').hidden=current!=='brain'||!cuts?.landmarks[landmark];
}

async function prepareSections(retry=false){
  if(cuts||cutsPending||(cutsFailed&&!retry))return;
  cutsPending=true;
  cutsFailed=false;
  const request=new AbortController();
  const timeout=setTimeout(()=>request.abort(),10000);
  try{
    const response=await fetch('sections/index.json',{signal:request.signal,cache:retry?'reload':'default'});
    if(!response.ok)throw Error('Section index request failed');
    const bytes=await response.arrayBuffer();
    if(await hashBytes(bytes)!==sectionIndexHash)throw Error('Section index differs from the atlas release');
    cuts=JSON.parse(new TextDecoder().decode(bytes));
  }catch{
    cutsFailed=true;
  }finally{
    clearTimeout(timeout);
    cutsPending=false;
  }
  // Read the current bookmark only if the visitor is still looking at a section.
  if(current==='brain'&&cut)readFragment();
  else showBrainModes();
}
function showOrganCaption(key){
  const caption=$('view-caption');
  const text=organs[key][1];
  const destinations={
    cord:['spinal sections','#scene=plate&plate=cord'],
    heart:['medulla','#scene=brain&landmark=medulla'],
    colon:['separate tissue preparation','#scene=plate&plate=enteric'],
  };
  const destination=destinations[key];
  if(!destination){caption.textContent=text;return;}
  const [words,href]=destination;
  const at=text.indexOf(words);
  if(at<0){caption.textContent=text;return;}
  const link=document.createElement('a');
  link.href=href;link.textContent=words;
  caption.replaceChildren(text.slice(0,at),link,text.slice(at+words.length));
}
function sourceCaption(key){
  if(current==='brain'){
    const [title,,id,caption,source]=brain[key];
    $('view-title').textContent=title;$('view-caption').textContent=caption;
    sourceLink($('view-source'),sources.allen);
    if(id)$('view-source').append(document.createTextNode(' · Allen parcel '+id));
    if(source!=='allen'){const a=document.createElement('a');a.href=sources[source][1];a.textContent='Independent reference';$('view-source').append(' · ',a);}
  }else if(current==='body'){
    $('view-title').textContent=organs[key][0];showOrganCaption(key);sourceLink($('view-source'),sources.hra);
  }else{
    const p=plates[key];$('view-title').textContent=p.name;
    $('view-caption').textContent=p.read+(current==='stem'?' These transverse sections are from a different human donor, a 61-year-old woman. The right half includes the midline. The authors cut parallel to the pontomesencephalic junction.':'');
    sourceLink($('view-source'),[p.source,p.url]);
    const a=document.createElement('a');a.textContent=p.rights;a.href=p.license;$('view-source').append(' · ',a);
  }
}
function refreshHash(mode='push'){
  const q=new URLSearchParams({scene:current,[{brain:'landmark',stem:'plate',body:'organ',plate:'plate'}[current]]:landmark});
  if(cut&&current==='brain'){
    q.set('cut',['caudal','central','rostral'][cutIndex]);
    if(pickedPoint)q.set('voxel',pickedPoint.join(','));
  }
  if(routeId){q.set('route',routeId);q.set('step',stepIndex);}
  const fragment='#'+q;
  if(onlineSelection){
    onlineSelection.href=onlineAtlas+fragment;
    onlineSelection.hidden=current==='brain'&&cut&&!cutPoint;
  }
  if(current==='body')$('organ-gallery').querySelector('a').href='organ/index.html'+fragment;
  if(fragment===location.hash)return;
  if(mode==='push')history.pushState(null,'',fragment);
  if(mode==='replace')history.replaceState(null,'',fragment);
}
let cutRequest;
let cutPoint,pickedPoint,press;
const picker=$('cut-picker');
function clearPoint(){
  cutPoint=pickedPoint=press=undefined;
  picker.setAttribute('hidden','');
  $('cut-inspection').hidden=true;
  $('cut-readout').textContent='';
}
function validCutPoint(point,j){
  return point?.length===3 && point.every(Number.isInteger) && point[1]===j
    && point[0]>=0 && point[0]<cuts.width && point[2]>=0 && point[2]<cuts.height;
}
function selectPoint(point,info,manual,write=true){
  cutPoint=point;
  pickedPoint=manual?point:undefined;
  const [i,,k]=point;
  $('cut-mark').setAttribute('transform','translate('+(i+.5)+' '+(cuts.height-k-.5)+')');
  setNativePoint(point);
  const affine=cuts.qform.voxelToRASmm;
  const position=voxelLabel((axis,value)=>affine[axis][3]+affine[axis][axis]*value,point);
  const report=label=>{$('cut-readout').textContent=label+' · '+position;};
  if(!manual){report(info.name+' ('+info.acronym+', '+info.labelId+')');return;}
  // Move the cursor within the current section without adding a history entry per voxel.
  if(write)refreshHash('replace');
  report('Reading atlas label…');
  loadAtlasLabels().then(source=>{
    if(cutPoint!==point)return;
    const id=source.label(point);
    report(id===0?'Unlabelled atlas voxel (0)':source.describe(id));
  }).catch(()=>{
    if(cutPoint===point)report('Label unavailable. Select the point again to retry.');
  });
}
// Another touch, including one outside the section, cancels the pending voxel pick.
window.addEventListener('pointerdown',event=>{
  if(press?.type==='touch' && event.pointerType==='touch' && event.pointerId!==press.id)press=undefined;
},{capture:true});
picker.addEventListener('pointerdown',event=>{
  if(event.isPrimary && event.button===0)press={id:event.pointerId,type:event.pointerType,x:event.clientX,y:event.clientY};
});
picker.addEventListener('pointercancel',()=>{press=undefined;});
picker.addEventListener('lostpointercapture',event=>{
  if(press?.id===event.pointerId)press=undefined;
});
function movedPastTap(event,start){
  return Math.hypot(event.clientX-start.x,event.clientY-start.y)>5;
}
// A drag can leave the section and come back before release.
window.addEventListener('pointermove',event=>{
  const start=press;
  if(start?.id!==event.pointerId)return;
  if(movedPastTap(event,start)||event.getCoalescedEvents?.().some(sample=>movedPastTap(sample,start)))press=undefined;
},{capture:true,passive:true});
picker.addEventListener('pointerup',event=>{
  const start=press;
  press=undefined;
  if(!cutPoint || !start || start.id!==event.pointerId || movedPastTap(event,start))return;
  // The SVG and the verified image share the same aspect-preserving grid cell.
  const screen=picker.getScreenCTM();
  if(!screen)return;
  const pixel=new DOMPoint(event.clientX,event.clientY).matrixTransform(screen.inverse());
  const point=[Math.floor(pixel.x),cutPoint[1],cuts.height-1-Math.floor(pixel.y)];
  if(validCutPoint(point,cutPoint[1]))selectPoint(point,cuts.landmarks[landmark],true);
});
picker.addEventListener('keydown',event=>{
  const step=arrowSteps[event.key];
  if(!cutPoint||!step||event.altKey||event.ctrlKey||event.metaKey)return;
  event.preventDefault();
  const point=[Math.max(0,Math.min(cuts.width-1,cutPoint[0]+step[0])),cutPoint[1],
    Math.max(0,Math.min(cuts.height-1,cutPoint[2]+step[1]))];
  selectPoint(point,cuts.landmarks[landmark],true);
});
let displayedCutURL;
function resetCutImage(){
  clearPoint();
  cutRequest?.abort();
  cutRequest=undefined;
  const image=$('cut-image');
  image.hidden=true;
  image.removeAttribute('src');
  if(displayedCutURL)URL.revokeObjectURL(displayedCutURL);
  displayedCutURL=undefined;
  $('cut-retry').hidden=true;
}
function setNativePoint(xyz){
  $('native-link').hidden=!xyz;
  if(xyz)$('native-point').href='../index.html#atlas-labels-v2/be23763c15386f2f211105f1e8144a6887e7615571229090e209b1c78355d378/-98,-134,-72/0.5/'+xyz.join(',')+'/highlight';
  else $('native-point').removeAttribute('href');
}
async function loadCut(info,slice,retry=false,savedPoint){
  const request=new AbortController();
  cutRequest=request;
  $('cut-position').textContent='Loading section…';
  $('view-caption').textContent='';
  setNativePoint(null);
  let imageURL;
  try{
    const response=await fetch(slice.image,{signal:request.signal,cache:retry?'reload':'default'});
    if(!response.ok)throw Error('Section request failed');
    const bytes=await response.arrayBuffer();
    if(await hashBytes(bytes)!==slice.sha256)throw Error('Section differs from the atlas index');
    if(request.signal.aborted)return;
    const image=$('cut-image');
    imageURL=URL.createObjectURL(new Blob([bytes],{type:'image/png'}));
    image.src=imageURL;
    await image.decode();
    if(request.signal.aborted)return;
    if(image.naturalWidth!==cuts.width||image.naturalHeight!==cuts.height)throw Error('Section dimensions differ from the atlas grid');
    displayedCutURL=imageURL;
    imageURL=undefined;
    image.alt=brain[landmark][0]+', coronal atlas slice '+slice.j+', '+slice.selectedVoxels+' source-left highlighted voxels.';
    image.hidden=false;
    $('cut-position').textContent=(slice.direction||slice.position)+' · j '+slice.j+' · A '+slice.apMm+' mm';
    $('view-caption').textContent='Coronal section of the Allen atlas annotation. Orange marks '+slice.selectedVoxels+' source-left voxels with label '+info.labelId+' on this slice. Each pixel represents 0.5 mm along each displayed axis. L and R are anatomical left and right in the reference atlas.'+(info.labelId===10467?' Here 10467 is the residual parent label. Its orange voxels cover only part of the hypothalamus; several subregions have separate labels.':'');
    picker.setAttribute('viewBox','0 0 '+cuts.width+' '+cuts.height);
    picker.removeAttribute('hidden');
    $('cut-inspection').hidden=false;
    const restore=validCutPoint(savedPoint,slice.j);
    selectPoint(restore?savedPoint:slice.inspectIJK,info,restore,false);
    refreshHash('none');
  }catch(error){
    if(request.signal.aborted)return;
    $('cut-image').removeAttribute('src');
    $('cut-position').textContent='This section could not be verified.';
    $('cut-retry').hidden=false;
  }finally{
    if(imageURL)URL.revokeObjectURL(imageURL);
  }
}
function show(scene,key,historyMode='push',retryCut=false,savedPoint){
  const request=++viewRequest;
  const isPlate=scene==='stem'||scene==='plate';
  plateStatus.hidden=true;
  if(isPlate&&!plates){
    plateStatus.textContent='Loading reference plates…';
    plateStatus.hidden=false;
    platesReady.then(index=>{
      if(request!==viewRequest)return;
      if(index)show(scene,key,historyMode,retryCut,savedPoint);
      else plateStatus.textContent='Reference plates unavailable. Reload the atlas to try again.';
    });
    return;
  }
  resetCutImage();
  const entries=scene==='brain'?Object.entries(brain).map(([k,v])=>[k,v[0]]):scene==='body'?Object.entries(organs).map(([k,v])=>[k,v[0]]):(scene==='stem'?stemKeys:tissueKeys).map(k=>[k,plates[k].name]);
  current=scene;landmark=entries.some(([k])=>k===key)?key:first[scene];prefs[scene]=landmark;
  $('landmark').replaceChildren(...entries.map(([k,name])=>new Option(name,k)));$('landmark').value=landmark;
  $('view-label').textContent={brain:'Brain landmark',stem:'Section level',body:'Organ selection',plate:'Tissue reference'}[scene];
  for(const b of document.querySelectorAll('[data-scene]'))b.setAttribute('aria-pressed',String(b.dataset.scene===scene));
  $('organ-gallery').hidden=scene!=='body';
  for(const id of ['brain','body','plate']){$(id+'-pane').hidden=id==='plate'?!isPlate:scene!==id;$(id+'-controls').hidden=$(id+'-pane').hidden;}
  if(scene==='brain')void prepareSections(retryCut);
  showBrainModes();
  const sectionInfo=cuts?.landmarks[landmark];
  if(scene!=='brain'||(cuts&&!sectionInfo))cut=false;
  const showCut=scene==='brain'&&cut;
  $('cut-pane').hidden=!showCut;$('cut-controls').hidden=!showCut;
  $('surface').setAttribute('aria-pressed',String(!showCut));$('section').setAttribute('aria-pressed',String(showCut));
  if(showCut){
    $('brain-pane').hidden=true;$('brain-controls').hidden=true;
    $('cut-back').disabled=!sectionInfo||cutIndex===0;$('cut-forward').disabled=!sectionInfo||cutIndex===2;
  }else if(scene==='brain'){
    const still=$('brain-start').querySelector('img');still.src='brain/'+landmark+'.webp';still.alt=brain[landmark][0]+' · rendered atlas reference';
    if(brainReady)snapBrain();
    else openBrainSurface();
  }else if(scene==='body'){
    if(!bodyPromise){
      $('body-status').textContent='Loading the four organ surfaces…';
      bodyPromise=import('./body.js').then(m=>m.createBody($('organ-canvas'),key=>{leaveRoute();show('body',key);})).catch(()=>{
        $('body-status').textContent='Interactive graphics unavailable. Open the static organ view in the atlas.';return null;
      });
    }
    bodyPromise.then(body=>{if(body&&current==='body'){$('body-status').textContent='';body.select(landmark);}});
  }else{
    const p=plates[landmark];$('plate-image').src=p.file;$('plate-image').alt=p.name+'. '+p.modality;
    $('open-image').href=p.file;$('full-image').href=p.file;
    $('plate-prev').hidden=scene!=='stem';$('plate-next').hidden=scene!=='stem';
    $('plate-prev').disabled=landmark===stemKeys[0];$('plate-next').disabled=landmark===stemKeys.at(-1);
  }
  sourceCaption(landmark);
  const parcel=scene==='brain'?brain[landmark][2]:null;
  $('native-point').textContent=showCut?'Open the marked voxel in all three planes':'Inspect this atlas voxel in all three planes';
  if(showCut){
    if(sectionInfo)loadCut(sectionInfo,sectionInfo.slices[cutIndex],retryCut,savedPoint);
    else{
      $('cut-position').textContent=cutsFailed?'The section list could not be verified.':'Loading the section list…';
      $('cut-retry').hidden=!cutsFailed;
      $('view-caption').textContent='';
      setNativePoint(null);
    }
  }else setNativePoint(locations[parcel]?.left);
  refreshHash(historyMode);
}
$('cut-retry').onclick=()=>readFragment(true);
$('section').onclick=()=>{cut=true;cutIndex=1;show('brain',landmark);};
$('surface').onclick=()=>{cut=false;show('brain',landmark);};
$('cut-back').onclick=()=>{cutIndex--;show('brain',landmark);};$('cut-forward').onclick=()=>{cutIndex++;show('brain',landmark);};
const compactCircuit=matchMedia('(max-width: 52em)');
const routeNavigation=$('route-navigation');
const stepTitle=$('step-title');
const wayfinding=$('wayfinding');
const previousStep=$('back');
const nextStep=$('forward');
const stage=document.querySelector('.stage');
const circuitChoice=document.querySelector('.circuit-choice');

function placeRouteNavigation(){
  const bySpecimen=compactCircuit.matches&&Boolean(routeId);
  const atSpecimen=wayfinding.parentElement===routeNavigation;
  const focus=document.activeElement;
  routeNavigation.hidden=!bySpecimen;
  if(bySpecimen===atSpecimen)return;
  if(bySpecimen)routeNavigation.append(stepTitle,wayfinding);
  else{
    $('family').after(stepTitle);
    $('step-source').after(wayfinding);
  }
  if(focus && focus!==document.activeElement && !focus.closest('[hidden]')){
    focus.focus({preventScroll:true});
  }
}

function keepRouteInView(anchor){
  if(!compactCircuit.matches)return;
  // Keep the circuit controls and the specimen in view when the reader takes a step.
  if(anchor.getBoundingClientRect().top<0 || stage.getBoundingClientRect().bottom>innerHeight){
    anchor.scrollIntoView({block:'start',behavior:'auto'});
  }
}

function openRouteStep(index,fromList=false){
  const focus=document.activeElement;
  stepIndex=index;
  routeRender();
  if(focus===nextStep&&nextStep.disabled)previousStep.focus({preventScroll:true});
  if(focus===previousStep&&previousStep.disabled)nextStep.focus({preventScroll:true});
  if(!compactCircuit.matches)return;
  if(fromList)stepTitle.focus({preventScroll:true});
  keepRouteInView(routeNavigation);
}

function routeRender(openPlace=true,historyMode='push'){
  const route=routes[routeId];$('route').value=routeId;$('route-content').hidden=!route;$('route-intro').hidden=Boolean(route);
  placeRouteNavigation();
  if(!route){refreshHash(historyMode);return;}
  const step=route.stops[stepIndex];
  $('family').textContent=route.family+' · '+step.kind;stepTitle.textContent=step.name;$('step-copy').textContent=step.text;
  sourceLink($('step-source'),sources[step.source]);$('progress').textContent=(stepIndex+1)+' of '+route.stops.length;
  previousStep.disabled=stepIndex===0;nextStep.disabled=stepIndex===route.stops.length-1;
  const steps=$('steps');
  if(steps.dataset.route!==routeId){
    steps.replaceChildren(...route.stops.map((s,i)=>{
      const item=document.createElement('li'),b=document.createElement('button'),kind=document.createElement('span');
      b.textContent=s.name;kind.textContent=s.kind;b.append(kind);
      b.onclick=()=>openRouteStep(i,true);item.append(b);return item;
    }));
    steps.dataset.route=routeId;
  }
  steps.querySelector('[aria-current="step"]')?.removeAttribute('aria-current');
  steps.children[stepIndex].firstElementChild.setAttribute('aria-current','step');
  if(openPlace){cut=false;cutIndex=1;show(...step.where.split(':'),historyMode);}
}
$('route').add(new Option('Choose a pathway…',''));
for(const [id,r] of Object.entries(routes))$('route').add(new Option(r.title,id));
$('route').onchange=()=>{
  routeId=$('route').value;stepIndex=0;
  if(!routeId){++viewRequest;plateStatus.hidden=true;}
  routeRender();
  if(routeId)keepRouteInView(circuitChoice);
};
compactCircuit.addEventListener('change',placeRouteNavigation);
previousStep.onclick=()=>openRouteStep(stepIndex-1);nextStep.onclick=()=>openRouteStep(stepIndex+1);
function leaveRoute(){if(routeId){routeId='';stepIndex=0;routeRender(false,'none');}}
for(const b of document.querySelectorAll('[data-scene]'))b.onclick=()=>{leaveRoute();show(b.dataset.scene,prefs[b.dataset.scene]);};
$('landmark').onchange=()=>{const chosen=$('landmark').value;leaveRoute();show(current,chosen);};
$('reset-brain').onclick=()=>{rotation=false;$('roll').setAttribute('aria-pressed','false');frame.classList.remove('rolled');snapBrain();};
$('roll').onclick=()=>{rotation=!rotation;frame.classList.toggle('rolled',rotation);$('roll').setAttribute('aria-pressed',String(rotation));};
$('left').onclick=async()=>(await bodyPromise)?.orbit(-Math.PI/8);$('right').onclick=async()=>(await bodyPromise)?.orbit(Math.PI/8);
$('reset-body').onclick=async()=>(await bodyPromise)?.reset();
$('plate-prev').onclick=()=>{leaveRoute();show('stem',stemKeys[stemKeys.indexOf(landmark)-1]);};$('plate-next').onclick=()=>{leaveRoute();show('stem',stemKeys[stemKeys.indexOf(landmark)+1]);};
function readFragment(retryCut=false){
  const q=new URLSearchParams(location.hash.slice(1));
  routeId=Object.hasOwn(routes,q.get('route'))?q.get('route'):'';
  stepIndex=routeId?Math.max(0,Math.min(routes[routeId].stops.length-1,parseInt(q.get('step'),10)||0)):0;
  const scene=q.get('scene');
  const cp=['caudal','central','rostral'].indexOf(q.get('cut'));cut=cp>=0;cutIndex=cp>=0?cp:1;
  if(routeId&&!Object.hasOwn(first,scene)){routeRender(true,'none');return;}
  const raw=q.get('voxel')||'';
  const savedPoint=/^\d{1,3},\d{1,3},\d{1,3}$/.test(raw)?raw.split(',').map(Number):undefined;
  if(Object.hasOwn(first,scene))show(scene,q.get({brain:'landmark',stem:'plate',body:'organ',plate:'plate'}[scene])||first[scene],'none',retryCut,savedPoint);
  else show('brain','medial','none');
  routeRender(false,'none');
}
readFragment();window.addEventListener('hashchange',()=>readFragment());
