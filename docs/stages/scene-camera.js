const clamp=(n,a,b)=>Math.min(b,Math.max(a,n));
const defaults={tilt:0,zoom:100,x:0,y:0};
const limits={tilt:[-65,65],zoom:[40,340],x:[-140,140],y:[-140,140]};
export function bindSceneCamera(canvas, angle, render) {
  const state={...defaults}, points=new Map();
  const dragButton=document.getElementById('scene-pan');
  let panMode=false, yaw=Number(angle.value);
  angle.addEventListener('input',()=>{yaw=Number(angle.value);});
  function update(key,value) {
    state[key]=clamp(value,...limits[key]);
  }
  function rotate(dx,dy) {
    yaw=((yaw+dx+540)%360)-180;
    angle.value=Math.round(yaw);
    update('tilt',state.tilt+dy);
  }
  function pan(dx,dy) {
    update('x',state.x+dx*100/canvas.clientWidth);
    update('y',state.y+dy*100/canvas.clientHeight);
  }
  function zoom(ratio){update('zoom',state.zoom*ratio);}
  function reset(){Object.assign(state,defaults);angle.value=yaw=0;render();}
  dragButton.addEventListener('click',()=>{
    panMode=!panMode;dragButton.setAttribute('aria-pressed',String(panMode));
  });
  document.getElementById('scene-zoom-in').onclick=()=>{zoom(1.23);render();};
  document.getElementById('scene-zoom-out').onclick=()=>{zoom(1/1.23);render();};
  document.getElementById('scene-reset').onclick=reset;
  const arrows={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]};
  function cameraKey(e){
    if(e.ctrlKey||e.metaKey||e.altKey)return;
    if(arrows[e.key]) {
      const [a,b]=arrows[e.key];
      if(e.shiftKey||panMode)pan(20*a,20*b);else rotate(8*a,6*b);
    } else if(e.key==='+'||e.key==='=')zoom(1.18);
    else if(e.key==='-')zoom(1/1.18);
    else if(e.key==='Home'){reset();e.preventDefault();e.stopPropagation();return;}
    else return;
    e.preventDefault();e.stopPropagation();render();
  }
  canvas.addEventListener('keydown',cameraKey);
  dragButton.addEventListener('keydown',e=>{
    if(panMode&&Object.hasOwn(arrows,e.key))cameraKey(e);
  });
  canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(-clamp(e.deltaY,-180,180)*.003));render();},{passive:false});
  canvas.addEventListener('contextmenu',e=>e.preventDefault());
  let viewport;
  function syncViewport() {
    const current=[window.innerWidth,window.innerHeight,screen.orientation?.angle,canvas.clientWidth,canvas.clientHeight].join('/');
    if(viewport!==current){
      for(const point of points.values())point.reanchor=true;
      viewport=current;
    }
  }
  canvas.addEventListener('pointerdown',e=>{
    syncViewport();
    if(e.button!==0&&e.button!==2)return;
    canvas.focus({preventScroll:true});canvas.setPointerCapture(e.pointerId);
    points.set(e.pointerId,{x:e.clientX,y:e.clientY});
  });
  function pair() {
    const [a,b]=points.values();
    return {x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.hypot(a.x-b.x,a.y-b.y)};
  }
  canvas.addEventListener('pointermove',e=>{
    const old=points.get(e.pointerId);if(!old)return;
    syncViewport();
    if([...points.values()].some(point=>point.reanchor)){
      // Screen rotation gives the same held contacts new coordinates. Wait for each
      // new anchor before applying rotation, pan or pinch in the new viewport.
      points.set(e.pointerId,{x:e.clientX,y:e.clientY,dragging:old.dragging});
      return;
    }
    // A slightly unsteady tap can inspect a part without orbiting its camera.
    if(points.size===1&&!old.dragging&&Math.hypot(e.clientX-old.x,e.clientY-old.y)<=4)return;
    const two=points.size===2?pair():null;
    points.set(e.pointerId,{x:e.clientX,y:e.clientY,dragging:true});
    if(two){
      const next=pair();pan(next.x-two.x,next.y-two.y);if(two.d>1&&next.d>1)zoom(next.d/two.d);
    }else if(points.size===1){
      const dx=e.clientX-old.x,dy=e.clientY-old.y;
      if(e.shiftKey||e.buttons===2||panMode)pan(dx,dy);else rotate(dx*.6,dy*.38);
    }
    render();
  });
  for(const event of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(event,e=>points.delete(e.pointerId));
  return {state,read(params){
    yaw=Number(angle.value);
    for(const [k,def] of Object.entries(defaults)){
      const raw=params.get(k);
      const n=raw!==null&&/^-?\d+$/.test(raw)?Number(raw):def;
      state[k]=Number.isSafeInteger(n)&&n>=limits[k][0]&&n<=limits[k][1]?n:def;
    }
  },write(params){for(const k of Object.keys(defaults))if(state[k]!==defaults[k])params.set(k,Math.round(state[k]));}};
}
