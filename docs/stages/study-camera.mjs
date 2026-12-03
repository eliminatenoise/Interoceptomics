import '../viewer/recording-camera.js';

const assigned = new WeakMap();
// A study may replace its recording while keeping the same canvas. Reuse its
// controls and route input to the current model.
export function bindStudyCamera(canvas,hooks) {
  const previous=assigned.get(canvas);
  if(previous){previous.hooks=hooks;return previous.state;}
  const tools=document.createElement('div');
  tools.className='buttons study-camera-controls';tools.setAttribute('role','group');
  tools.setAttribute('aria-label',(canvas.getAttribute('aria-label')||'Model')+' camera');
  for(const [action,name] of [['pan','Pan'],['farther','Zoom out'],['closer','Zoom in'],['reset','Reset view']]) {
    const b=document.createElement('button');b.type='button';b.textContent=name;b.dataset.camera=action;
    if(action==='pan')b.setAttribute('aria-pressed','false');
    tools.append(b);
  }
  canvas.after(tools);canvas.tabIndex=0;canvas.style.touchAction='none';
  const description=canvas.getAttribute('aria-label')||'3D model.';
  canvas.setAttribute('aria-label',description+' Arrows rotate, Shift and arrows pan, plus and minus zoom, and Home resets the camera.');
  const record={hooks,state:null};
  record.state=window.bindRecordingCamera(canvas,tools,{
    rotate:(dx,dy)=>record.hooks.rotate(dx,dy),
    rotateDrag:(dx,dy)=>record.hooks.rotateDrag(dx,dy),
    resetView:()=>record.hooks.resetView(),
    draw:()=>record.hooks.draw(),
    pick:(x,y)=>record.hooks.pick?.(x,y)
  });
  record.state.visible=on=>{tools.hidden=!on;tools.style.display=on?'':'none';};
  assigned.set(canvas,record);
  return record.state;
}

// Keep an existing yaw slider and the new pointer/keyboard camera in step.
export function bindAngleCamera(canvas,slider,initialTilt,draw) {
  let yaw=Number(slider.value),tilt=initialTilt;
  slider.addEventListener('input',()=>{yaw=Number(slider.value);});
  function move(dx,dy) {
    yaw=((yaw+dx+540)%360)-180;
    slider.value=Math.round(yaw);
    tilt=Math.max(-1.45,Math.min(1.45,tilt+dy));
  }
  const camera=bindStudyCamera(canvas,{
    rotate(x,y){move(x*180/Math.PI,y);},
    rotateDrag(x,y){move(x*.55,-y*.012);},
    resetView(){yaw=Number(slider.defaultValue);slider.value=yaw;tilt=initialTilt;},
    draw
  });
  Object.defineProperty(camera,'tilt',{get:()=>tilt,configurable:true});
  return camera;
}
