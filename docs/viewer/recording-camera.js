// The examination light sits over the projection. Source pixels, model time and the camera remain under the viewer's control.
(function () {
  const doc = document;
  const bySurface = new WeakMap();
  let installed = false;
  let lightsPaused = false;
  const lights = new Set();
  const reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  try { lightsPaused = sessionStorage.getItem('recording-inspection-paused') === 'yes'; } catch {}

  function installDocument() {
    if (installed) return;
    installed = true;
    const mark = doc.createElement('span');
    mark.className = 'recording-letter';
    Object.assign(mark.style,{position:'fixed',boxSizing:'border-box',pointerEvents:'none',zIndex:'2000',borderBottom:'2px solid #bd8243',background:'rgba(217,164,80,.11)',borderRadius:'2px'});
    mark.setAttribute('aria-hidden', 'true');
    mark.hidden = true;
    doc.body.appendChild(mark);
    let last = null, queued = false, clearAfter;
    function positionMark(event) {
      if (!event || event.target?.closest?.('textarea,input,[contenteditable=true]')) { mark.hidden = true; return; }
      const x = event.clientX, y = event.clientY;
      const hit = doc.caretPositionFromPoint?.(x, y);
      const range = hit ? null : doc.caretRangeFromPoint?.(x, y);
      const node = hit?.offsetNode ?? range?.startContainer;
      if (!node || node.nodeType !== Node.TEXT_NODE || !event.target?.contains?.(node)) { mark.hidden = true; return; }
      const offset = hit?.offset ?? range.startOffset;
      for (const at of [offset, offset - 1]) {
        if (at < 0 || at >= node.length || !node.data[at].trim()) continue;
        const glyph = doc.createRange();
        glyph.setStart(node, at); glyph.setEnd(node, at + 1);
        const b = glyph.getBoundingClientRect();
        if (!b.width || x < b.left || x > b.right || y < b.top || y > b.bottom) continue;
        Object.assign(mark.style,{left:b.left+'px', top:b.top+'px', width:b.width+'px',height:b.height+'px'});
        mark.hidden = false;
        return;
      }
      mark.hidden = true;
    }
    doc.addEventListener('pointermove', e => {
      if (e.pointerType === 'touch' || e.buttons) return;
      last = e;
      if (!queued) {
        queued = true;
        requestAnimationFrame(() => { queued = false; positionMark(last); });
      }
    }, {passive:true});
    doc.addEventListener('pointerdown', e => {
      last=null; clearTimeout(clearAfter); positionMark(e); mark.dataset.pressed='';mark.style.background='rgba(217,164,80,.33)';
    }, {passive:true});
    const finish = e => {
      delete mark.dataset.pressed;mark.style.background='rgba(217,164,80,.11)';
      if (e.pointerType === 'touch') clearAfter=setTimeout(() => {mark.hidden=true;},280);
    };
    doc.addEventListener('pointerup',finish,{passive:true});
    doc.addEventListener('pointercancel',finish,{passive:true});
    function hideLetter(){ last=null;mark.hidden=true; }
    doc.addEventListener('scroll',hideLetter,{capture:true,passive:true});
    doc.addEventListener('pointerout',e=>{if(!e.relatedTarget)hideLetter();},{passive:true});
    window.addEventListener('blur',hideLetter);
    window.addEventListener('resize',hideLetter,{passive:true});
    const updateAnimation = () => {for (const fn of lights) fn();};
    reduce.addEventListener?.('change', updateAnimation);
    doc.addEventListener('visibilitychange', updateAnimation);
  }

  window.bindRecordingInspection = function(surface, controls) {
    if (bySurface.has(surface)) return;
    installDocument();
    const frame=doc.createElement('div');
    frame.className='recording-light';frame.hidden=true;frame.setAttribute('aria-hidden','true');
    const wash=doc.createElement('div'), spot=doc.createElement('div');
    wash.className='recording-light-wash';spot.className='recording-light-spot';frame.append(wash,spot);
    Object.assign(frame.style,{position:'fixed',overflow:'hidden',pointerEvents:'none',zIndex:'4',contain:'strict',borderRadius:'4px'});
    Object.assign(wash.style,{position:'absolute',inset:'-45%',pointerEvents:'none',opacity:'.8',background:'linear-gradient(108deg,transparent 31%,rgba(237,206,149,.035) 43%,rgba(242,218,159,.10) 49%,rgba(250,231,176,.035) 54%,transparent 66%)'});
    Object.assign(spot.style,{position:'absolute',display:'none',width:'clamp(50px,24%,110px)',aspectRatio:'1',transform:'translate(-50%,-50%)',borderRadius:'50%',boxSizing:'border-box',background:'radial-gradient(closest-side,rgba(255,232,165,.20),rgba(252,231,179,.065) 56%,transparent 100%)'});
    doc.body.appendChild(frame);
    const pass=wash.animate?.([{transform:'translate3d(-23%,0,0)'},{transform:'translate3d(23%,0,0)'}],{duration:13000,iterations:Infinity,direction:'alternate',easing:'ease-in-out'});
    pass?.pause();
    let visible=false, armed=false, pinned=false, contact=null, needsRect=false, touchFade;
    let xx=.5, yy=.5;
    function toggle(label, click) {
      const b=doc.createElement('button');
      b.type='button';b.textContent=label;b.dataset.inspectionControl='';
      b.addEventListener('click',click);controls.appendChild(b);return b;
    }
    function drawSpot(){
      spot.style.left=(xx*100)+'%';spot.style.top=(yy*100)+'%';
      spot.style.display=pinned||frame.hasAttribute('data-tracking')?'block':'none';
      spot.style.border=pinned?'1px dashed rgba(248,215,144,.75)':'none';
    }
    function at(e){const b=surface.getBoundingClientRect();if(b.width&&b.height){xx=Math.max(0,Math.min(1,(e.clientX-b.left)/b.width));yy=Math.max(0,Math.min(1,(e.clientY-b.top)/b.height));drawSpot();}}
    const pin=toggle('Pin light',()=>{
      armed=!armed;
      pinned=armed;
      if(!armed)delete frame.dataset.pinned;else frame.dataset.pinned='';
      pin.setAttribute('aria-pressed',String(armed));
      pin.textContent=armed?'Release light':'Pin light';drawSpot();
    });
    pin.setAttribute('aria-pressed','false');
    const pause=toggle('Pause light',()=>{
      lightsPaused=!lightsPaused;
      try{sessionStorage.setItem('recording-inspection-paused',lightsPaused?'yes':'no');}catch{}
      for(const fn of lights)fn();
    });
    function animation(){
      const quiet=lightsPaused||reduce.matches;
      const rest=quiet||doc.hidden||!visible;
      frame.toggleAttribute('data-paused',rest);
      if(rest){wash.style.visibility='hidden';pass?.pause();}else{wash.style.visibility='visible';pass?.play();}
      pause.textContent=lightsPaused?'Resume light':'Pause light';
      pause.setAttribute('aria-pressed',String(lightsPaused));
      pause.hidden=reduce.matches;
    }
    lights.add(animation);animation();
    function layout(){
      needsRect=false;
      const b=surface.getBoundingClientRect();
      frame.hidden=!visible || !b.width || !b.height || getComputedStyle(surface).visibility==='hidden';
      if(frame.hidden)return;
      Object.assign(frame.style,{left:b.left+'px',top:b.top+'px',width:b.width+'px',height:b.height+'px'});
    }
    const later=()=>{if(!needsRect&&visible){needsRect=true;requestAnimationFrame(layout);}};
    const observer=new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;layout();animation();});
    observer.observe(surface);
    const resize=new ResizeObserver(later);resize.observe(surface);
    doc.addEventListener('scroll',later,{capture:true,passive:true});
    window.addEventListener('resize',later,{passive:true});
    surface.addEventListener('pointermove',e=>{
      if(e.buttons||pinned)return;
      frame.dataset.tracking='';at(e);
    },{passive:true});
    surface.addEventListener('pointerleave',()=>{delete frame.dataset.tracking;drawSpot();});
    surface.addEventListener('pointerdown',e=>{
      clearTimeout(touchFade);
      if(!e.isPrimary){contact=null;return;}
      contact={id:e.pointerId,x:e.clientX,y:e.clientY};
      if(!pinned){frame.dataset.tracking='';at(e);}
    },{passive:true});
    surface.addEventListener('pointerup',e=>{
      if(!contact||e.pointerId!==contact.id)return;
      if(Math.hypot(e.clientX-contact.x,e.clientY-contact.y)<6){at(e);if(armed)frame.dataset.pinned='';}
      if(e.pointerType==='touch')touchFade=setTimeout(()=>{delete frame.dataset.tracking;drawSpot();},650);
      contact=null;
    },{passive:true});
    surface.addEventListener('pointercancel',()=>{contact=null;delete frame.dataset.tracking;drawSpot();},{passive:true});
    surface.addEventListener('focus',()=>{frame.dataset.tracking='';drawSpot();});
    surface.addEventListener('blur',()=>{delete frame.dataset.tracking;drawSpot();});
    // Some stage routes replace a surface in place after a recording changes.
    const detach = new MutationObserver(()=>{
      if(surface.isConnected)return;
      detach.disconnect();observer.disconnect();resize.disconnect();clearTimeout(touchFade);
      doc.removeEventListener('scroll',later,true);window.removeEventListener('resize',later);
      lights.delete(animation);pass?.cancel();frame.remove();pin.remove();pause.remove();bySurface.delete(surface);
    });
    detach.observe(doc.body,{childList:true,subtree:true});
    bySurface.set(surface,frame);
  };
}());
/* Camera controls for orthographic recording viewers. Pan is a fraction of the
   current plotting area; neither pan nor zoom changes the recorded coordinates. */
window.bindRecordingCamera = function (canvas, controls, {rotate, rotateDrag, resetView, draw, pick}) {
  window.bindRecordingInspection(canvas, controls);
  const state={zoom:1,x:0,y:0};
  const pointers=new Map();
  const panButton=controls.querySelector('[data-camera="pan"]');
  const clamp=(value,low,high)=>Math.min(high,Math.max(low,value));
  let panMode=false, tap=null;
  function zoom(ratio){state.zoom=clamp(state.zoom*ratio,.3,6);}
  function pan(x,y){
    state.x=clamp(state.x+x/canvas.clientWidth,-1.5,1.5);
    state.y=clamp(state.y+y/canvas.clientHeight,-1.5,1.5);
  }
  function reset(){
    Object.assign(state,{zoom:1,x:0,y:0});resetView();
  }
  controls.addEventListener('click',e=>{
    const cmd=e.target.closest('[data-camera]')?.dataset.camera;
    if(cmd==='pan'){
      panMode=!panMode;panButton.setAttribute('aria-pressed',String(panMode));return;
    }
    if(cmd==='closer')zoom(1.25);
    else if(cmd==='farther')zoom(0.8);
    else if(cmd==='reset')reset();
    else return;
    draw();
  });
  const arrows={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]};
  function cameraKey(e){
    if(e.altKey||e.metaKey||e.ctrlKey)return;
    const delta=Object.hasOwn(arrows,e.key)?arrows[e.key]:null;
    if(e.currentTarget===panButton&&(!panMode||!delta))return;
    if(delta){
      if(e.shiftKey||panMode)pan(delta[0]*18,delta[1]*18);
      else rotate(delta[0]*.12,-delta[1]*.12);
    }else if(e.key==='+'||e.key==='=')zoom(1.2);
    else if(e.key==='-')zoom(1/1.2);
    else if(e.key==='Home')reset();
    else return;
    e.preventDefault();draw();
  }
  canvas.addEventListener('keydown',cameraKey);
  panButton?.addEventListener('keydown',cameraKey);
  canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(-clamp(e.deltaY,-160,160)*.003));draw();},{passive:false});
  canvas.addEventListener('contextmenu',e=>e.preventDefault());
  canvas.addEventListener('pointerdown',e=>{
    if(e.button!==0&&e.button!==2)return;
    tap=!pointers.size && e.button===0 ? {id:e.pointerId,x:e.clientX,y:e.clientY} : null;
    canvas.focus({preventScroll:true});canvas.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId,[e.clientX,e.clientY]);
  });
  function pair(){
    const [a,b]=pointers.values();
    return [(a[0]+b[0])/2,(a[1]+b[1])/2,Math.hypot(a[0]-b[0],a[1]-b[1])];
  }
  canvas.addEventListener('pointermove',e=>{
    const old=pointers.get(e.pointerId);if(!old)return;
    if(tap&&Math.hypot(tap.x-e.clientX,tap.y-e.clientY)>5)tap=null;
    const before=pointers.size===2?pair():null;
    pointers.set(e.pointerId,[e.clientX,e.clientY]);
    if(before){
      const after=pair();pan(after[0]-before[0],after[1]-before[1]);
      if(before[2]>1&&after[2]>1)zoom(after[2]/before[2]);
    }else if(pointers.size===1){
      const dx=e.clientX-old[0],dy=e.clientY-old[1];
      if(panMode||e.shiftKey||e.buttons===2)pan(dx,dy);else if(rotateDrag)rotateDrag(dx,dy);else rotate(dx*.009,-dy*.009);
    }
    draw();
  });
  canvas.addEventListener('pointerup',e=>{
    if(tap?.id===e.pointerId&&pick){
      const rect=canvas.getBoundingClientRect();pick(e.clientX-rect.left,e.clientY-rect.top);
    }
  });
  for(const event of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(event,e=>{
    pointers.delete(e.pointerId);if(tap?.id===e.pointerId)tap=null;
  });
  state.reset=()=>{reset();draw();};
  return state;
};
