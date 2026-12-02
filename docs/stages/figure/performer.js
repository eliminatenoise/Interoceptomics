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
uniform mat4 pose[9];
uniform mat4 view;
uniform float selected;
varying vec3 pigment;
void main() {
  mat4 joint=pose[int(joints.x)]*weights.x+pose[int(joints.y)]*weights.y+pose[int(joints.z)]*weights.z;
  vec3 xyz=(joint*vec4(position,1.)).xyz;
  mat3 m=mat3(joint);
  vec3 n=normalize(mat3(cross(m[1],m[2]),cross(m[2],m[0]),cross(m[0],m[1]))*normal);
  vec3 toward=normalize(vec3(-.55,.86,1.));
  float shade=.43+.52*max(0.,dot(n,toward))+.12*max(0.,dot(n,vec3(.67,.25,-.70)));
  vec3 g=1.-step(vec3(1.1),abs(joints-vec3(selected+.5)));
  float picked=dot(weights,g);
  vec3 colour=vec3(.78,.64,.50);
  float shoulder=.40+(.10*abs(position.y-2.40));
  bool sleeve=abs(position.x)<shoulder+.12 && position.y>1.50;
  bool shirt=position.y<2.58 && position.y>1.48 && sleeve;
  bool shorts=position.y<=1.54 && position.y>1.06 && abs(position.x)<.47;
  if(shirt)colour=vec3(.43,.57,.57);
  if(shorts)colour=vec3(.27,.34,.38);
  colour=mix(colour,vec3(.38,.89,.70),.75*picked);
  vec3 halfVector=normalize(toward+vec3(0.,0.,1.));
  pigment=colour*shade+vec3(.037*pow(max(0.,dot(n,halfVector)),18.));
  gl_Position=view*vec4(xyz,1.);
}`;
const fs=`precision mediump float;
varying vec3 pigment;
void main(){gl_FragColor=vec4(pigment,1.);}`;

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
  buffer(Float32Array.from(unpack(surface.positions,Int16Array),v=>v/surface.positionScale));
  attr('position',3,gl.FLOAT);
  buffer(unpack(surface.normals,Int8Array));attr('normal',3,gl.BYTE,true);
  buffer(unpack(surface.binding,Uint8Array));attr('joints',3,gl.UNSIGNED_BYTE,false,6,0);attr('weights',3,gl.UNSIGNED_BYTE,true,6,3);
  const indices=unpack(surface.indices,Uint16Array);buffer(indices,gl.ELEMENT_ARRAY_BUFFER);
  const locs=Object.fromEntries(['view','pose[0]','selected'].map(k=>[k,gl.getUniformLocation(program,k)]));
  gl.enable(gl.DEPTH_TEST);
  gl.clearColor(0,0,0,0);
  return {canvas,gl,locs,count:indices.length};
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
  gl.uniform1f(locs.selected,1+2*names.indexOf(selected));
  gl.drawElements(gl.TRIANGLES,count,gl.UNSIGNED_SHORT,0);
  ctx.drawImage(canvas,-panX*width,-panY*height,width,height);
  return true;
}
