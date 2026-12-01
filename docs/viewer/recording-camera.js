/* Camera controls for orthographic recording viewers. Pan is a fraction of the
   current plotting area; neither pan nor zoom changes the recorded coordinates. */
window.bindRecordingCamera = function (canvas, controls, {rotate, rotateDrag, resetView, draw, pick}) {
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
  canvas.addEventListener('keydown',e=>{
    if(e.altKey||e.metaKey||e.ctrlKey)return;
    const delta={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key];
    if(delta){
      if(e.shiftKey||panMode)pan(delta[0]*18,delta[1]*18);
      else rotate(delta[0]*.12,-delta[1]*.12);
    }else if(e.key==='+'||e.key==='=')zoom(1.2);
    else if(e.key==='-')zoom(1/1.2);
    else if(e.key==='Home')reset();
    else return;
    e.preventDefault();draw();
  });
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
