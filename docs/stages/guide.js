import {backslashDownload,bindCompanions,cameraRestart,measurementField,neuroSurgeUrl} from './companions.js';
import {allSteps,groups,visions,technicalPage} from './roadmap.js';
import * as scripts from './roadmap.js';
import {sceneInfo,showScene} from './scene.js';
import {bindSceneCamera} from './scene-camera.js';
import {bindInspection} from './scene-inspect.js';
import {readWalkingView,restoreWalkingView,selectWalkingLimb,writeWalkingView} from './recording/view.js';
import {bindWTrack,readWTrackView} from './recording/wtrack/view.js';
import {mazeViewRow,showMazeRecording} from './recording/maze.js';
import {mountOrientation} from './recording/orientation/view.js';
import {bindFloorForce} from './recording/treadmill/floor-force/panel.mjs';
import {showWristRecording,wristView,waitForWristView} from './recording/wrist.js';

const $=id=>document.getElementById(id);

function showScriptPages(slide) {
  const technical = $('script-link');
  const simple = $('script-simple');
  const heading = $('script-slide');
  const fullPage = technicalPage(slide);
  const shortPage = scripts.simplePage?.(slide);
  function destination(a, edition, page) {
    const name = document.createElement('span');
    const number = document.createElement('small');
    name.textContent = edition;
    number.textContent = 'Page ' + page;
    a.href = '../current/Interoceptomics-Script-' + edition + '.pdf#page=' + page;
    a.setAttribute('aria-label', edition + ' script, page ' + page + ', slide ' + slide + ' (PDF)');
    a.replaceChildren(name, ' ', number);
    a.hidden = false;
  }
  // During a site update an earlier copy of the guide may still be open.
  if (!simple || !heading) {
    technical.href = '../current/Interoceptomics-Script-Technical.pdf#page=' + fullPage;
    technical.textContent = 'Technical script · slide ' + slide + ' · page ' + fullPage;
    return;
  }
  heading.textContent = 'Slide ' + slide + ' · Scripts (PDF)';
  heading.hidden = false;
  if (Number.isInteger(shortPage)) destination(simple, 'Simple', shortPage);
  else { simple.hidden = true; simple.removeAttribute('href'); }
  destination(technical, 'Technical', fullPage);
}

// The standalone launcher replaces the hosted game chooser with this local route.
const bundledGuide=neuroSurgeUrl==='/open-neurosurge/';
const external={
  model:'https://eliminatenoise.github.io/NeuroTranslation/',
  arm:'https://github.com/eliminatenoise/NeuroTranslation/tree/main/benchmarks/daily-sports-arm',
  atlas:'https://github.com/eliminatenoise/Interoceptomics/raw/main/downloads/atlas-viewer/Interoceptomics-Atlas-Viewer.zip',
  atlasGuide:bundledGuide ? '../packages/backslash/Backslash-Atlas/README.html' : 'https://github.com/eliminatenoise/Interoceptomics#backslash-of-the-brain'
};
const limbs={
  'left-arm':['Left arm','1'],'left-leg':['Left leg','2'],'right-leg':['Right leg','3'],'right-arm':['Right arm','4']
};
const publicGuide='https://eliminatenoise.github.io/Interoceptomics/stages/';
const readerLinks=document.querySelectorAll('[data-stage-reader]');
const manualLink=$('manual-stage-link'), shareFeedback=$('share-feedback');
const referenceOptions=['matched','delayed','off'];
const shareFields=['time','angle','tilt','zoom','x','y','reference','limb','wrist-row','wrist-cutoff','wrist-inputs'];
const companions=bindCompanions($('companions'), $('walk-reader'),selectCompanion);
const canvas=document.querySelector('.scene canvas');
const inspectScene=bindInspection(canvas);
const sceneCamera=bindSceneCamera(canvas,$('angle'),renderScene);
canvas.addEventListener('performerready',renderScene);
const orientation=mountOrientation($('orientation-player'),'277f1235b5e7bdb9bd51718d8f28b5fb21edfa4f330979f6659269293d1aa557');
let current,localOrigin,wtrack,copyAttempt=0;

const treadmillSection=$('treadmill');
const treadmillDetails=$('treadmill-controls');
let treadmillPlayer, treadmillStage=null;
function showTreadmill() {
  const available=current?.id==='0.1' || current?.id==='movement-model';
  treadmillSection.hidden=!available;
  // Both stages share the panel. Re-enter show() to pause at the current frame.
  const stage=available && treadmillDetails.open ? current.id : null;
  if(stage===treadmillStage)return;
  treadmillStage=stage;
  if(stage){
    treadmillPlayer??=bindFloorForce($('treadmill-player'),'07b15c924390f7e1022e5f011b6c69df2cf1454bf5452ad89dc44d13f7fb65c0','treadmill');
    void treadmillPlayer.show(()=>treadmillStage===stage);
  }else{
    treadmillPlayer?.hide();
  }
}
treadmillDetails.addEventListener('toggle',showTreadmill);

const last={small:'map-brain2body',big:'0.1'};
const historyViews=new Map();
// Spike table positions belong to one visit, never to the shared address.
const spikePositions=new WeakMap();
let historyEntry,latestHistoryEntry=0,orientationEntry;

function openHistoryView(){
  const entry=history.state?.stageGuideEntry;
  if(Number.isSafeInteger(entry)&&entry>0){
    historyEntry=entry;
    latestHistoryEntry=Math.max(latestHistoryEntry,entry);
  }else{
    historyEntry=++latestHistoryEntry;
    history.replaceState({...history.state,stageGuideEntry:historyEntry},'');
  }
  orientationEntry=null;
  const cached=historyViews.get(historyEntry);
  if(current?.id!=='0.4')return cached;
  orientationEntry=history.state?.stageOrientationEntry;
  if(typeof orientationEntry!=='string'){
    orientationEntry=crypto.randomUUID?.()??(performance.timeOrigin+'-'+historyEntry+'-'+Date.now());
    history.replaceState({...history.state,stageOrientationEntry:orientationEntry},'');
  }
  if(cached)return cached;
  try{
    const saved=JSON.parse(sessionStorage.getItem('stage-guide-orientation/'+orientationEntry));
    if(saved?.route===location.href&&typeof saved.view==='string')return new URLSearchParams(saved.view);
  }catch{}

}

function clearShare(){
  copyAttempt++;
  shareFeedback.textContent='';
  manualLink.hidden=true;
}
function readInteger(params,name,minimum,maximum){
  const value=params.get(name);
  const number=Number(value);
  return value!==null && /^-?\d+$/.test(value) && Number.isSafeInteger(number) &&
    number>=minimum && number<=maximum ? String(number) : null;
}
function captureView(keepPendingWrist=false){
  const view=new URLSearchParams({time:$('moment').value,angle:$('angle').value});
  sceneCamera.write(view);
  if(!$('mode-wrap').hidden)view.set('reference',$('mode').value);
  if(!$('limb-wrap').hidden)view.set('limb',$('limb').value);
  if(!$('recording').hidden)writeWalkingView(view);
  for(const [name,value] of Object.entries(wristView(keepPendingWrist)))view.set(name,value);
  if(!$('wtrack-forecast').hidden){
    const selection=wtrack?.selection();
    if(selection)view.set('wtrack',selection);
  }
  const mazeRow=mazeViewRow();
  if(mazeRow!==null)view.set('maze-row',mazeRow);
  orientation.writeSelection(view);
  const measurement=companions.measurement();
  if(measurement)view.set(...measurement);
  return view;
}
// Associate snapshots with the tab's actual browser history entries. Visiting
// the same shared address again as a new entry uses the link's original frame.
function saveOrientationEntry(route,view){
  if(!orientationEntry||!view.has('orientation-session'))return;
  try{
    sessionStorage.setItem('stage-guide-orientation/'+orientationEntry,
      JSON.stringify({route,view:view.toString()}));
  }catch{}
}
window.addEventListener('pagehide',()=>{
  if(orientationEntry)saveOrientationEntry(location.href,captureView(true));
});
function locationFor(step,companion,view){
  const query=view?.toString();
  return '#'+step+(companion?'/'+companion:'')+(query?'?'+query:'');
}
let displayedURL;
function selectCompanion(step,companion){
  clearShare();
  history.replaceState(history.state,'',locationFor(step,companion,location.hash.includes('?')?captureView(true):null));
  displayedURL=location.href;
  updateReaderLinks();
}
async function copyView(){
  clearShare();
  const attempt=copyAttempt;
  const pending=waitForWristView();
  if(pending){
    shareFeedback.textContent='Waiting for the wrist recording…';
    const ready=await pending;
    if(attempt!==copyAttempt)return;
    if(!ready){
      shareFeedback.textContent='The wrist recording could not load. Try again before copying the view.';
      return;
    }
  }
  const companion=$('companions').hidden?null:$('companion-choice').value;
  const url=new URL(publicGuide);
  const hash=locationFor(current.id,companion,captureView());
  history.replaceState(history.state,'',hash);
  displayedURL=location.href;
  url.hash=hash;
  try{
    await navigator.clipboard.writeText(url.href);
    if(attempt===copyAttempt)shareFeedback.textContent='Link copied.';
  }catch{
    if(attempt!==copyAttempt)return;
    const input=manualLink.querySelector('input');
    input.value=url.href;
    manualLink.hidden=false;
    input.focus();
    input.select();
    shareFeedback.textContent='Copy the selected address.';
  }
}
function link(text,href,separateTab=false){
  const a=document.createElement('a');
  a.textContent=text;a.href=href;
  if(separateTab){a.target='_blank';a.rel='noopener noreferrer';}
  return a;
}
function resource(text,href,separateTab=false){$('resources').append(link(text,href,separateTab));}
function updateReaderLinks(){
  if(!current)return;
  const companion=$('companions').hidden ? null : $('companion-choice').value;
  const route=locationFor(current.id,companion,captureView(true)).slice(1);
  for(const reader of readerLinks){
    const url=new URL(reader.href);
    url.searchParams.set('stage',route);
    reader.href=url.href;
  }
}
function renderScene(){
  const t=Number($('moment').value),angle=Number($('angle').value);
  $('moment-out').textContent=t+'%';$('angle-out').textContent=angle+'°';
  const regions=[];
  const state=showScene(canvas,current,$('limb').value,t/100,angle,$('mode').value,sceneCamera.state,regions);
  inspectScene(current.id,regions);
  $('scene-caption').textContent=state;
  $('figure-source').hidden=!canvas.dataset.performer;
  updateReaderLinks();
}
function row(name,description,source){
  const div=document.createElement('div'), dt=document.createElement('dt'),dd=document.createElement('dd');
  dt.textContent=name;dd.textContent=description;
  if(source)dd.append(' ',link(...source));
  div.append(dt,dd);$('coverage-data').append(div);
}
function updateCoverage(){
  if(current.group.vision!=='small')return;
  const id=$('limb').value,[name,key]=limbs[id],rightArm=id==='right-arm';
  $('coverage-title').textContent=name+' · movement coverage';
  $('coverage-data').replaceChildren();
  row('Game control','Press '+key+' in NeuroSurge to select the '+name.toLowerCase()+'. W/A/S/D move the virtual limb.', ['Play NeuroSurge',neuroSurgeUrl,true]);
  const movement=id.endsWith('arm')?'bend or straighten the elbow':'bend or straighten the knee';
  row('Words to avatar','Press F to open the Command box in NeuroSurge and enter “'+(id.startsWith('right')?'Bend my right ':'Bend my left ')+(id.endsWith('arm')?'elbow':'knee')+'” to '+movement+'. On supported browsers, you can dictate the same instruction. The five-sensor forecast uses recorded movement signals.');
  const cameraAction=rightArm?'uses the image to estimate shoulder abduction and elbow bend':id==='left-arm'?'uses the imaged wrist and upper arm to steer the virtual reaching hand and estimate elbow bend':'estimates the selected knee’s bend from the imaged hip, knee and ankle';
  row('Camera preview','Press C to open the motion recorder. Under Follow, choose a limb, then select Start camera to request video.'+(bundledGuide?'':' '+cameraRestart)+' The '+name.toLowerCase()+' mode '+cameraAction+'. These are estimates from the image. Browser checks used simulated camera input.');
  row('Earlier held-out study',rightArm?'A walking study predicted three future accelerometer axes from a right-arm sensor, 120 milliseconds ahead. Two people were held out. Mean absolute error in the stored sensor units was 0.855 for the Transformer, 0.781 for ridge and 1.182 for repeating the last reading. Ridge won.':'The earlier held-out assessment used a right-arm sensor. The five-placement walking example above includes this limb in its training data.',['Read the right-arm study',external.arm]);
  row('Missing observations','The game pose and camera landmarks do not measure brain activity, spinal signals, muscle electrical activity, force or sensory feedback. Named tasks still need their own synchronized observations.');
}
function renderLocal(){
  const g=current.group, id=current.id, model=current.companion;
  let path='START-HERE.html',help='The local home page lists the four companion viewers.';
  if(g.vision==='small'&&model){
    path='Noninvasive-Experiments/tools/interactive.html?view='+model;
    help='Opens the corresponding interactive human task illustration. Its view is simulated.';
  }else if(model){
    path='Invasive-Experiments/tools/viewer.html?view='+model;
    help='Opens the selected Stage 0–2 illustration in the local 3D viewer.';
  }else if(/^[345]\./.test(id)){
    path='Brain-Agent-Experiments/index.html';
    help='In the local viewer, choose '+id+' '+current.title+'. It opens its first view by default.';
  }else if(g.vision==='small'){
    path='Noninvasive-Experiments/index.html';
    help='The local human-task viewer contains the four proposed human experiments.';
  }
  $('local-link').hidden=!localOrigin;
  if(localOrigin)$('local-link').href=new URL(path,localOrigin+'/').href;
  else $('local-link').removeAttribute('href');
  $('local-help').textContent=help;
}
function render(directionFocus=false){
  const fragment=location.hash.slice(1);
  const [route,query]=fragment.split('?',2);
  const [id,model,...extra]=route.split('/');
  clearShare();
  current=allSteps.find(s=>s.id===id) ||allSteps[0];
  const g=current.group,vision=g.vision,small=vision==='small';
  const validStep=current.id===id && extra.length===0;
  const rawView=new URLSearchParams(validStep?query:undefined);
  const view=new URLSearchParams();
  for(const field of shareFields)if(rawView.has(field))view.set(field,rawView.get(field));
  if(small)readWalkingView(rawView,view);
  const field=measurementField(model);
  const measurement=field&&rawView.get(field);
  if(measurement&&measurement.length<=300)view.set(field,measurement);
  const showWTrack=current.id==='0.2';
  if(showWTrack){
    const selection=readWTrackView(rawView);
    if(selection)view.set('wtrack',selection);
    const mazeRow=readInteger(rawView,'maze-row',0,Number.MAX_SAFE_INTEGER);
    if(mazeRow!==null)view.set('maze-row',mazeRow);
  }
  if(current.id==='0.4'){
    for(const field of ['orientation-session','orientation-frame']){
      if(rawView.has(field))view.set(field,rawView.get(field));
    }
  }
  const cachedView=openHistoryView();
  const visibleView=cachedView??view;
  last[vision]=current.id;
  for(const k of Object.keys(visions)){
    $(k+'-link').href='#'+last[k];
    $(k+'-link').setAttribute('aria-current',String(k===vision));
  }
  const select=$('group-select');
  select.replaceChildren();
  for(const section of groups.filter(item=>item.vision===vision)){
    select.add(new Option(section.title,section.steps[0].id,false,section===g));
  }
  $('step-list').replaceChildren();
  for(const s of g.steps){
    const a=link((/^\d/.test(s.id)?s.id+' · ':'')+s.title,'#'+s.id);
    if(s.id===current.id)a.setAttribute('aria-current','step');
    $('step-list').append(a);
  }
  const ix=allSteps.indexOf(current),same=allSteps.filter(s=>s.group.vision===vision),sidx=same.indexOf(current)+1;
  $('previous').disabled=ix===0;$('next').disabled=ix===allSteps.length-1;
  $('ordinal').textContent=visions[vision].name+' · '+sidx+' of '+same.length;
  $('progress').style.width=(sidx/same.length*100)+'%';
  $('title').textContent=(/^\d/.test(current.id)?current.id+' · ':'')+current.title;
  $('group-name').textContent=g.title;$('question').textContent=current.question;$('evidence').textContent=current.evidence;
  if(current.id==='0.1')
    $('evidence').append(' ',link('Forecast the next sensory spike from hand movement and force','#0.1/area2NextSpike'), ' · ',link('Compare recorded and simulated handle paths','#0.1/area2HandleDynamics'), ' · ',link('Turn the sensor axes on a recorded reach','#0.1/planarReachFrame'));
  if(current.id==='map-brain2body')
    $('evidence').append(' ',link('See how a shared pulse checks brain and wheel clocks in a mouse recording',
      'https://eliminatenoise.github.io/NeuroTranslation/joint-alpha/probe-wheel-clock/'));
  showScriptPages(current.slide);
  let spikeFocus;
  $('wtrack-forecast').hidden = !showWTrack;
  if (showWTrack) {
    wtrack ??= bindWTrack($('wtrack-forecast'));
    wtrack.restore(visibleView.get('wtrack'));
    for(const {area,top,atEnd,focused} of spikePositions.get(cachedView)??[]){
      if(!area.getClientRects().length)continue;
      area.scrollTop=atEnd ? area.scrollHeight : top;
      if(focused)spikeFocus=area;
    }
  }
  showMazeRecording(showWTrack,visibleView.get('maze-row'));
  const showOrientation = current.id === '0.4';
  $('orientation').hidden = !showOrientation;
  orientation.setActive(showOrientation,visibleView);
  showTreadmill();
  showWristRecording(current.id === 'map-brain2body',visibleView);
  $('coverage').hidden=!small;$('recording').hidden=!small;
  $('limb-wrap').hidden=!small && current.scene!=='body';
  $('mode-wrap').hidden=!(current.scene.includes('replay')||current.scene==='guide');
  $('moment').value=readInteger(visibleView,'time',0,100)??'35';
  $('angle').value=readInteger(visibleView,'angle',-180,180)??'0';
  sceneCamera.read(visibleView);
  const reference=visibleView.get('reference');
  $('mode').value=!$('mode-wrap').hidden && referenceOptions.includes(reference)?reference:'matched';
  if(!$('limb-wrap').hidden && Object.hasOwn(limbs,visibleView.get('limb')))$('limb').value=visibleView.get('limb');
  if(small && (cachedView || query))restoreWalkingView(visibleView,$('limb').value);
  const meta=sceneInfo(current.scene);
  $('scene-title').textContent=meta.title;
  $('legend').replaceChildren();
  for(const [color,title] of meta.keys){
    const span=document.createElement('span'),dot=document.createElement('i');
    dot.style.background=color;span.append(dot,title);$('legend').append(span);
  }
  const selected=companions.showFor(current.id,validStep ? model : undefined,field&&visibleView.get(field));
  if(!selected&&field)view.delete(field);
  const canonical=locationFor(current.id,selected?model:null,view);
  if(canonical!=='#'+fragment)history.replaceState(history.state,'',canonical);
  displayedURL=location.href;
  $('resources').replaceChildren();
  if(small || ['0.1','movement-model','composite','5.3'].includes(current.id))
    resource('Inspect recordings in NeuroTranslate 0.0 ↗',external.model);
  if(['motorsensation','map-brain2body'].includes(current.id))
    resource('Compare recorded heart activity, chest vibration and breathing','../inside/');
  if(['motorsensation','humans'].includes(current.id))
    resource('Download the fingertip atlas (ZIP)',
      'https://raw.githubusercontent.com/eliminatenoise/Interoceptomics/main/downloads/fingertip-touch.zip');
  if(current.id==='handler')
    resource('Search and replay 26 tracked hand joints ↗','https://eliminatenoise.github.io/NeuroTranslation/hand-search/');
  if(['map-body2body','movement-model'].includes(current.id))
    resource('Follow 41 markers in three recorded movements ↗','https://eliminatenoise.github.io/NeuroTranslation/whole-body/');
  if(small){
    resource('Run the five-sensor forecast model ↗','https://github.com/eliminatenoise/NeuroTranslation/tree/main/benchmarks/daily-sports-limbs#open-the-local-demo');
    resource('Open the NeuroSurge game ↗',neuroSurgeUrl,true);
  }
  if(['0.1','0.3','0.4','0.5'].includes(current.id))
    resource('Follow a recorded rat and two brain cells on a W-track', '#0.2');
  if(!small){
    if(backslashDownload.stagesWithResource.includes(current.id))
      resource(backslashDownload.label,backslashDownload.url);
    resource('Download the reference brain atlas (ZIP) ↗',external.atlas);
    resource('Atlas instructions and attribution ↗',external.atlasGuide);
  }
  document.title=$('title').textContent+' · '+visions[vision].name+' · Interoceptomics';
  updateCoverage();renderLocal();renderScene();
  if(spikeFocus){
    spikeFocus.focus({preventScroll:true});
    const visit=historyEntry;
    requestAnimationFrame(()=>{
      if(history.state?.stageGuideEntry!==visit || document.activeElement!==spikeFocus ||
         !spikeFocus.getClientRects().length)return;
      const box=spikeFocus.getBoundingClientRect();
      if(box.top<8 || box.bottom>innerHeight-8)spikeFocus.scrollIntoView({block:'center',inline:'nearest',behavior:'instant'});
    });
  }else if(selected && !view.size){
    $('companion-choice').focus({preventScroll:true});
    $('companions').scrollIntoView({block:'start'});
  }else if(directionFocus || view.size)$('experiment').focus({preventScroll:true});
}
document.querySelector('.skip').addEventListener('click',event=>{
  // The URL fragment already identifies the active stage and companion.
  event.preventDefault();
  $('experiment').focus({preventScroll:true});
  $('experiment').scrollIntoView({block:'start'});
});
function move(delta){
  const s=allSteps[allSteps.indexOf(current)+delta];
  if(s)location.hash=s.id;
}
$('next').onclick=()=>move(1);$('previous').onclick=()=>move(-1);
$('copy-stage-link').addEventListener('click',copyView);
for(const reader of readerLinks){
  for(const event of ['click','auxclick','contextmenu'])reader.addEventListener(event,updateReaderLinks);
}
$('group-select').onchange=e=>location.hash=e.target.value;
for(const id of ['angle','moment','mode'])$(id).addEventListener('input',renderScene);
$('limb').onchange=()=>{
  if(!$('recording').hidden)selectWalkingLimb($('limb').value);
  renderScene();updateCoverage();
};
$('local-form').onsubmit=e=>{
  e.preventDefault();
  try{
    const u=new URL($('address').value.trim());
    if(u.protocol!=='http:'||!['127.0.0.1','localhost','[::1]'].includes(u.hostname)||u.username||u.password||u.search||u.hash||!['/','/START-HERE.html'].includes(u.pathname))throw Error();
    localOrigin=u.origin;
    $('local-status').textContent='Local address set for this tab. The model opens when you select the link.';
  }catch{
    localOrigin=null;
    $('local-status').textContent='Use the local HTTP address printed by the companion launcher, including its port.';
  }
  renderLocal();
};
document.addEventListener('keydown',event=>{
  if(event.defaultPrevented||event.altKey||event.ctrlKey||event.metaKey||event.shiftKey||event.target.closest('input,select,textarea,[contenteditable=true]'))return;
  if(['ArrowLeft','ArrowRight'].includes(event.key)){event.preventDefault();move(event.key==='ArrowRight'?1:-1);}
});
function restoreVisit(previousURL){
  // The previous view is still on screen after navigation has changed the URL.
  const previous=captureView(true);
  if(previous.has('wtrack')){
    const areas=$('wtrack-forecast').querySelectorAll('.wt-area');
    spikePositions.set(previous,Array.from(areas,area=>({
      area,top:area.scrollTop,focused:area===document.activeElement,
      atEnd:area.scrollTop>0 && area.scrollHeight-area.clientHeight-area.scrollTop<=1
    })));
  }
  historyViews.set(historyEntry,previous);
  saveOrientationEntry(previousURL,previous);
  render(true);
}
window.addEventListener('hashchange',event=>{
  if(event.newURL===location.href)restoreVisit(event.oldURL);
});
window.addEventListener('popstate',event=>{
  // Copy can give two separate visits the same URL. Traversing those visits
  // changes the history entry without firing hashchange.
  const next=event.state?.stageGuideEntry;
  if(displayedURL===location.href && Number.isSafeInteger(next) && next>0 && next!==historyEntry){
    restoreVisit(displayedURL);
  }
});
render();
new ResizeObserver(renderScene).observe(canvas);
