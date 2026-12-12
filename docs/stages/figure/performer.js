import surface from './surface.js';

const names = ['left-arm', 'left-leg', 'right-arm', 'right-leg'];
const unpack = (text, Type) => new Type(Uint8Array.from(atob(text), c => c.charCodeAt(0)).buffer);
const difference = (a, b) => a.map((v, i) => v - b[i]);
const unit = p => { const n = Math.hypot(...p); return p.map(v => v / n); };
const dot = (a, b) => a.reduce((s, v, i) => s + v*b[i], 0);
const cross = (a, b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];
const identity = [1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1];

// Move both ends of the segment to the programmed joints. Scale along its
// length; preserve cross-section and rotate the smoothly blended surface.
function segment(a, b, c, d) {
  const from = difference(b,a), to = difference(d,c), u = unit(from), v = unit(to);
  const axis=cross(u,v), k=1/(1+dot(u,v)), stretch=Math.hypot(...to)/Math.hypot(...from);
  const columns=identity.slice();
  for(let j=0;j<3;j++) {
    const e=[0,0,0];e[j]=1;
    const once=cross(axis,e), twice=cross(axis,once);
    for(let i=0;i<3;i++) columns[j*4+i]=e[i]+once[i]+k*twice[i]+v[i]*(stretch-1)*u[j];
  }
  for(let i=0;i<3;i++) columns[12+i]=c[i]-columns[i]*a[0]-columns[4+i]*a[1]-columns[8+i]*a[2];
  return columns;
}

const vs=`attribute vec3 position, normal, joints, weights;
uniform mat4 pose[9], view;
uniform mat3 camera;
varying mediump vec3 normalEye, rest;
varying mediump vec4 influence;
varying mediump float contact;

float pairWeight(float first) {
  return dot(weights,1.-step(vec3(1.),abs(joints-vec3(first+.5))));
}
void main() {
  mat4 joint=pose[int(joints.x)]*weights.x+pose[int(joints.y)]*weights.y+pose[int(joints.z)]*weights.z;
  vec3 xyz=(joint*vec4(position,1.)).xyz;
  mat3 m=mat3(joint);
  vec3 n=normalize(mat3(cross(m[1],m[2]),cross(m[2],m[0]),cross(m[0],m[1]))*normal);
  normalEye=camera*n;
  rest=position;
  influence=vec4(pairWeight(1.),pairWeight(3.),pairWeight(5.),pairWeight(7.));
  // Attenuate the floor bounce at a planted foot and below the chin.
  float neck=1.-smoothstep(.12,.34,length(position-vec3(0.,2.72,.12)));
  contact=(.68+.32*smoothstep(.0,.19,xyz.y))*(1.-.24*neck);
  gl_Position=view*vec4(xyz,1.);
}`;
const fs=`precision mediump float;
varying vec3 normalEye, rest;
varying vec4 influence;
varying float contact;
uniform vec4 activeLimb;
void main(){
  float arm=max(influence.x,influence.z);
  // Tailor the colours in the undeformed surface frame so cuffs follow the arm.
  float sleeve=dot(vec2(abs(rest.x)-.42,2.45-rest.y),vec2(.74,.673));
  float collar=2.63-.075*smoothstep(.05,.15,rest.z)*(1.-smoothstep(.065,.2,abs(rest.x)));
  float hem=rest.y-1.53;
  float cuff=.265-sleeve;
  bool shirt=hem>0. && rest.y<collar && (arm<.4||cuff>0.);
  bool shorts=hem<=0. && rest.y>1.065;
  float cloth=shirt||shorts?1.:0.;
  vec3 dye=vec3(.88,.63,.49);
  if(shirt){
    dye=vec3(.47,.67,.70);
    float seam=min(min(hem,collar-rest.y),arm>.4?cuff:1.);
    dye*=.73+.27*smoothstep(.011,.022,seam);
  }
  if(shorts){
    dye=vec3(.30,.40,.49);
    dye*=.74+.26*smoothstep(.014,.024,min(-hem,rest.y-1.065));
  }
  float active=smoothstep(.1,.85,dot(influence,activeLimb));
  dye=mix(dye,vec3(.29,.86,.605),active*.87);

  // A broad, warm examination lamp, cool skylight and back rim. Use eye-space
  // normals even at a rear or tilted view. Preserve the body's opaque contour.
  vec3 n=normalize(normalEye);
  vec3 key=normalize(vec3(-.63,.86,.82));
  float light=max(0.,(dot(n,key)+.18)/1.18);
  float sky=.5+.5*n.y;
  float edge=1.-clamp(n.z,0.,1.);
  float rim=pow(max(0.,dot(n,normalize(vec3(.88,.40,-.38)))),2.);
  vec3 fill=mix(vec3(.26,.24,.22),vec3(.44,.53,.62),sky);
  vec3 shade=fill+light*vec3(.75,.68,.61)+vec3(.09,.15,.19)*edge;
  float sheen=pow(max(0.,dot(n,normalize(key+vec3(0.,0.,1.)))),14.+cloth*6.);
  vec3 pigment=dye*shade*contact;
  pigment+=vec3(.14,.12,.095)*sheen*(1.-.64*cloth);
  pigment+=vec3(.35,.53,.56)*rim+vec3(.04,.085,.08)*active;
  gl_FragColor=vec4(pigment,1.);
}`;

function createPainter(canvas) {
  const gl=canvas.getContext('webgl',{antialias:true,alpha:true,premultipliedAlpha:true});
  if(!gl)return null;
  const program=gl.createProgram();
  for(const [type,source] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]) {
    const shader=gl.createShader(type);
    gl.shaderSource(shader,source);gl.compileShader(shader);
    if(!gl.getShaderParameter(shader,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(shader));
    gl.attachShader(program,shader);gl.deleteShader(shader);
  }
  gl.linkProgram(program);
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(program));
  gl.useProgram(program);
  function buffer(data,type=gl.ARRAY_BUFFER) {
    gl.bindBuffer(type,gl.createBuffer());gl.bufferData(type,data,gl.STATIC_DRAW);
  }
  function attr(name, size, type, normalized=false, stride=0, offset=0) {
    const loc=gl.getAttribLocation(program,name);
    gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,size,type,normalized,stride,offset);
  }
  const positions=Float32Array.from(unpack(surface.positions,Int16Array),v=>v/surface.positionScale);
  buffer(positions);
  attr('position',3,gl.FLOAT);
  buffer(unpack(surface.normals,Int8Array));attr('normal',3,gl.BYTE,true);
  const binding=unpack(surface.binding,Uint8Array);
  buffer(binding);attr('joints',3,gl.UNSIGNED_BYTE,false,6,0);attr('weights',3,gl.UNSIGNED_BYTE,true,6,3);
  const indices=unpack(surface.indices,Uint16Array);buffer(indices,gl.ELEMENT_ARRAY_BUFFER);
  const locs=Object.fromEntries(['view','pose[0]','camera','activeLimb'].map(k=>[k,gl.getUniformLocation(program,k)]));
  gl.enable(gl.DEPTH_TEST);
  gl.clearColor(0,0,0,0);
  return {canvas,gl,locs,count:indices.length,inspect:makeInspector(positions,binding,indices)};
}

let painter;
let visibleScene;

function redrawHumanScene() {
  if (visibleScene?.isConnected && visibleScene.dataset.performer) {
    visibleScene.dispatchEvent(new Event('performerready'));
  }
}

function initializePainter() {
  const canvas = document.createElement('canvas');
  const current = createPainter(canvas);
  if (!current) return null;
  canvas.addEventListener('webglcontextlost', event => {
    event.preventDefault();
    redrawHumanScene();
  });
  canvas.addEventListener('webglcontextrestored', () => {
    // The browser restored this canvas. Its previous buffers and program are invalid.
    try { painter = createPainter(canvas); } catch { painter = null; }
    redrawHumanScene();
  });
  return current;
}

export function paintPerformer(ctx, chains, selected, {width,height,dpr,scale,lift,az,el,panX,panY}) {
  visibleScene = ctx.canvas;
  if (painter === undefined) {
    try { painter = initializePainter(); } catch { painter = null; }
  }
  if(!painter || painter.gl.isContextLost())return false;
  const {canvas,gl,locs,count}=painter;
  const w=Math.round(width*dpr),h=Math.round(height*dpr);
  if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}
  const sx=2*scale/width,sy=2*scale/height,ca=Math.cos(az),sa=Math.sin(az),ce=Math.cos(el),se=Math.sin(el);
  const view=[sx*ca,-sy*sa*se,-sa*ce*.12,0, 0,sy*ce,-se*.12,0,
              -sx*sa,-sy*ca*se,-ca*ce*.12,0, 2*panX,-sy*lift*ce-2*panY,0,1];
  const pose=identity.slice();
  for(let i=0;i<names.length;i++) {
    const rest=surface.joints[i], target=chains[names[i]];
    for(let j=0;j<2;j++)pose.push(...segment(rest[j],rest[j+1],target[j],target[j+1]));
  }
  gl.viewport(0,0,w,h);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  gl.uniformMatrix4fv(locs.view,false,view);gl.uniformMatrix4fv(locs['pose[0]'],false,pose);
  gl.uniformMatrix3fv(locs.camera,false,[ca,-sa*se,sa*ce, 0,ce,se, -sa,-ca*se,ca*ce]);
  gl.uniform4fv(locs.activeLimb,names.map(name=>Number(name===selected)));
  gl.drawElements(gl.TRIANGLES,count,gl.UNSIGNED_SHORT,0);
  ctx.drawImage(canvas,-panX*width,-panY*height,width,height);
  return painter.inspect(view,pose,width,height);
}

// Pick on demand in CSS pixels. Keep the same triangle order, blended rig,
// orthographic view and depth convention as the WebGL draw. Reading a second
// draw back from WebGL would stall the next camera or pose update.
function makeInspector(positions,binding,indices) {
  const count=positions.length/3;
  const weights=new Uint8Array(4*count);
  const projected=new Float32Array(positions.length);
  // Each pair of rig segments belongs to one limb. Zero is the fixed body.
  for(let i=0;i<count;i++){
    for(let j=6*i;j<6*i+3;j++){
      const limb=(binding[j]+1)>>1;
      if(limb)weights[4*i+limb-1]+=binding[j+3];
    }
  }
  let depth=new Float32Array(0);
  return function inspect(view,pose,width,height){
    const w=Math.round(width),h=Math.round(height);
    let ids;
    function read(){
      if(ids)return ids;
      ids=new Uint8Array(w*h);
      if(depth.length<ids.length)depth=new Float32Array(ids.length);
      depth.fill(1,0,ids.length);
      for(let i=0;i<positions.length;i+=3){
        const x=positions[i],y=positions[i+1],z=positions[i+2];
        let u=0,v=0,t=0;
        for(let j=i*2;j<i*2+3;j++){
          const weight=binding[j+3]/255;
          if(!weight)continue;
          const p=binding[j]*16;
          u+=weight*(pose[p]*x+pose[p+4]*y+pose[p+8]*z+pose[p+12]);
          v+=weight*(pose[p+1]*x+pose[p+5]*y+pose[p+9]*z+pose[p+13]);
          t+=weight*(pose[p+2]*x+pose[p+6]*y+pose[p+10]*z+pose[p+14]);
        }
        // Subtract a half pixel so integer samples lie at pixel centres.
        projected[i]=(1+view[0]*u+view[8]*t+view[12])*w*.5-.5;
        projected[i+1]=(1-view[1]*u-view[5]*v-view[9]*t-view[13])*h*.5-.5;
        projected[i+2]=view[2]*u+view[6]*v+view[10]*t;
      }
      for(let i=0;i<indices.length;i+=3){
        const a=indices[i],b=indices[i+1],c=indices[i+2];
        const ax=projected[a*3],ay=projected[a*3+1],az=projected[a*3+2];
        const bx=projected[b*3],by=projected[b*3+1],bz=projected[b*3+2];
        const cx=projected[c*3],cy=projected[c*3+1],cz=projected[c*3+2];
        const left=Math.max(0,Math.ceil(Math.min(ax,bx,cx)));
        const right=Math.min(w-1,Math.max(ax,bx,cx));
        if(left>right)continue;
        const top=Math.max(0,Math.ceil(Math.min(ay,by,cy)));
        const bottom=Math.min(h-1,Math.max(ay,by,cy));
        if(top>bottom)continue;
        const area=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax);
        if(!area)continue;
        for(let y=top;y<=bottom;y++)for(let x=left;x<=right;x++){
          const u=((x-ax)*(cy-ay)-(y-ay)*(cx-ax))/area;
          const v=((y-ay)*(bx-ax)-(x-ax)*(by-ay))/area;
          const s=1-u-v;
          if(u<0||v<0||s<0)continue;
          const pixel=y*w+x,z=s*az+u*bz+v*cz;
          if(z>=depth[pixel]||z< -1)continue;
          depth[pixel]=z;
          // The four limb weights are interpolated, including at the shoulder
          // and hip. On the fixed body, use the neck in the rest mesh.
          const neck=s*positions[a*3+1]+u*positions[b*3+1]+v*positions[c*3+1];
          let id=neck>2.64?6:5;
          for(let k=0;k<4;k++){
            if(s*weights[4*a+k]+u*weights[4*b+k]+v*weights[4*c+k]>127.5){
              id=k+1;break;
            }
          }
          ids[pixel]=id;
        }
      }
      return ids;
    }
    return {w,h,read};
  };
}
