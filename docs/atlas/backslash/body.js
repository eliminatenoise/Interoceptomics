import {bindInspectionLight} from '../inspection-light.js';
import {organs, tint} from './organ/appearance.js';

const local = path => new URL(path, import.meta.url).href;
const keys = ['all', ...Object.keys(organs)];
const background = 0xf5f4ed;
const forward = [0, 0, 1];

async function organAsset(url, read, refresh) {
  // Keep a download alive as long as it keeps delivering bytes.
  async function attempt(options) {
    const request = new AbortController();
    let timer;
    function expectProgress() {
      clearTimeout(timer);
      timer = setTimeout(() => request.abort(), 20000);
    }
    expectProgress();
    try {
      const response = await fetch(url, {...options, signal: request.signal});
      if (!response.ok) return {status: response.status};
      expectProgress();
      const body = response.body?.pipeThrough(new TransformStream({
        transform(chunk, controller) {
          if (chunk.byteLength) expectProgress();
          controller.enqueue(chunk);
        },
        flush() { clearTimeout(timer); },
      }));
      const input = body ? new Response(body, {headers: response.headers}) : response;
      return {data: await read(input)};
    } finally {
      clearTimeout(timer);
    }
  }
  const failed = cause => Object.assign(new Error('Organ asset ' + cause + ': ' + url), {organDownload: true});
  const lost = error => error instanceof TypeError || error?.name === 'NetworkError' || error?.name === 'AbortError';
  let result;
  try {
    result = await attempt(refresh ? {cache: 'reload'} : undefined);
  } catch (error) {
    if (!lost(error)) throw error;
  }
  if (!result || [500, 502, 503, 504].includes(result.status)) {
    try {
      result = await attempt({cache: 'reload'});
    } catch (error) {
      if (!lost(error)) throw error;
      throw failed(error.name === 'AbortError' ? 'timed out' : 'unreachable');
    }
  }
  if ('status' in result) throw failed(result.status);
  return result.data;
}

function element(tag, cls, parent, text = '') {
  const node = document.createElement(tag);
  node.className = cls;
  node.textContent = text;
  parent.append(node);
  return node;
}

function shell(host) {
  if (!document.querySelector('link[data-hra-organ-style]')) {
    const style = document.createElement('link');
    style.rel = 'stylesheet';
    style.href = local('organ/body.css');
    style.dataset.hraOrganStyle = '';
    document.head.append(style);
  }
  if (getComputedStyle(host).position === 'static') host.style.position = 'relative';
  host.replaceChildren();
  const root = element('div', 'hra-organ', host);
  const field = element('div', 'hra-field', root);
  const orientation = element('span', 'hra-orientation', field);
  const callouts = element('div', 'hra-callouts', field);
  const scale = element('div', 'hra-scale', field);
  const scaleText = element('span', '', scale);
  const scaleBar = element('i', '', scale);
  const toolbar = element('div', 'hra-tools', root);
  const label = element('label', '', toolbar, 'Show');
  const parts = element('select', '', toolbar);
  parts.id = 'hra-parts-' + crypto.getRandomValues(new Uint32Array(1))[0];
  label.htmlFor = parts.id;
  const message = element('div', 'hra-message', toolbar);
  const readout = element('span', 'hra-readout', message);
  readout.setAttribute('role', 'status');
  readout.hidden = true;
  const note = element('span', 'hra-note', message);
  return {root, field, orientation, callouts, scale, scaleText, scaleBar, readout, toolbar, label, parts, note};
}

function stills(ui, initial, recover) {
  ui.field.querySelector('canvas')?.remove();
  ui.toolbar.querySelector('.hra-camera')?.remove();
  ui.scale.hidden = ui.parts.hidden = ui.label.hidden = ui.readout.hidden = true;
  ui.callouts.replaceChildren();
  ui.orientation.style.position = 'static';
  ui.orientation.setAttribute('aria-live', 'polite');
  ui.field.before(ui.orientation);
  ui.toolbar.hidden = false;
  ui.note.setAttribute('role', 'status');
  ui.note.textContent = 'Saved views show the whole organ. Use the turn buttons to see its front or back.';
  const cameraTools = element('div', 'hra-camera', ui.toolbar);
  const retry = element('button', '', cameraTools, 'Try 3D again');
  retry.type = 'button';
  retry.style.minHeight = '44px';
  let state = initial;
  let requested;
  const failedViews = new Set();
  let retryCount = 0;
  function show(retryFailed = false) {
    const {key, back} = state;
    const view = back ? 'back' : 'front';
    const name = organs[key]?.name || 'Cord, heart, colon and bladder';
    const {width, height} = ui.field.getBoundingClientRect();
    const layout = width >= height ? 'wide/' : 'narrow/';
    const url = local('organ/' + layout + key + '-' + view + '.webp');
    ui.root.dataset.organMode = 'stills';
    ui.root.dataset.organKey = key;
    if (requested?.url === url && !(retryFailed && requested.failed)) return;
    requested?.image.remove();
    const image = new Image();
    const viewRequest = {url, image, failed: false};
    requested = viewRequest;
    image.alt = name + ', seen from the ' + view + ' of the female Human Reference Atlas body.';
    ui.orientation.textContent = 'Loading saved view…';
    image.onload = () => {
      if (requested !== viewRequest) return;
      failedViews.delete(url);
      ui.field.prepend(image);
      ui.orientation.textContent = 'Saved view · ' + (back ? 'Posterior (back)' : 'Anterior (front)');
    };
    image.onerror = () => {
      if (requested !== viewRequest) return;
      viewRequest.failed = true;
      failedViews.add(url);
      ui.orientation.textContent = 'Saved view unavailable.';
    };
    const address = new URL(url);
    if (failedViews.has(url)) address.searchParams.set('view-retry', String(++retryCount));
    image.src = address.href;
  }
  const observer = new ResizeObserver(() => show());
  observer.observe(ui.field);
  show();
  const fallback = {
    select(key) { if (keys.includes(key)) { state = {key, part: 0}; show(true); } },
    orbit(delta) {
      if (delta) { state = {...state, back: !state.back, camera: null}; show(); }
    },
    reset() { state = {...state, back: false, camera: null}; show(true); },
    resize() { show(); },
    snapshot() { return state; },
    dispose() { observer.disconnect(); requested = undefined; }
  };
  retry.onclick = async () => {
    const restoreFocus = document.activeElement === retry;
    retry.disabled = true;
    ui.note.textContent = 'Opening the 3D model…';
    if (await recover(fallback, retry, restoreFocus)) return;
    ui.note.textContent = '3D is still unavailable. You can keep using these saved views.';
    retry.disabled = false;
  };
  return fallback;
}

export async function createBody(host, onSelect) {
  const ui = shell(host);
  let engine;

  async function recover(fallback, retry, restoreFocus) {
    const next = shell(document.createElement('div'));
    let candidate;
    try {
      candidate = await createInteractive(next, true);
      candidate.restore(fallback.snapshot());
    } catch (error) {
      candidate?.dispose();
      console.info('Cord and organ model could not reopen in 3D.', error);
      return false;
    }
    const focus = restoreFocus && (document.activeElement === retry || document.activeElement === document.body) &&
      host.getClientRects().length > 0;
    fallback.dispose();
    engine = candidate;
    host.replaceChildren(next.root);
    engine.resize();
    if (focus) next.field.querySelector('canvas').focus({preventScroll:true});
    return true;
  }

  try {
    engine = await createInteractive(ui);
  } catch (error) {
    console.info('Cord and organ model opened as saved views.', error);
    engine = stills(ui, {key:'all', part:0}, recover);
    if (error?.organDownload) ui.note.textContent = 'The 3D model did not download. ' + ui.note.textContent;
  }
  return {
    select(key) { engine.select(key); },
    orbit(delta) { engine.orbit(delta); },
    reset() { engine.reset(); },
    resize() { engine.resize(); }
  };

  async function createInteractive(ui, refresh = false) {
    const [THREE, {GLTFLoader}, {OrbitControls}] = await Promise.all([
      import('three'), import('../vendor/three/examples/jsm/loaders/GLTFLoader.js'),
      import('../vendor/three/examples/jsm/controls-OrbitControls.js')
    ]);
    const renderer = new THREE.WebGLRenderer({antialias: true, alpha: false});
    const cleanup = [];
    const listeners = new AbortController();
    function dispose() {
      if (listeners.signal.aborted) return;
      listeners.abort();
      try {
        for (const release of cleanup.reverse()) release();
      } finally {
        renderer.dispose();
        if (!renderer.getContext().isContextLost()) renderer.forceContextLoss();
      }
    }
    try {
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      renderer.setClearColor(background);
      renderer.outputColorSpace = THREE.SRGBColorSpace;
      renderer.toneMapping = THREE.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.03;
      const modelUrl = local('organs.glb');
      const [file, meta] = await Promise.all([
        organAsset(modelUrl, response => response.arrayBuffer(), refresh),
        organAsset(local('organ-source.json'), response => response.json(), refresh)
      ]);
      const {scene} = await new GLTFLoader().parseAsync(file, new URL('./', modelUrl).href);
      const loaded = new Set();
      scene.traverse(mesh => {
        if (!mesh.isMesh) return;
        loaded.add(mesh.geometry);
        for (const material of [mesh.material].flat()) if (material) loaded.add(material);
      });
      cleanup.push(() => { for (const resource of loaded) resource.dispose(); });
      if (renderer.getContext().isContextLost()) throw new Error('Graphics context lost while loading');
      return mountInteractive(ui, {scene, meta}, {THREE, OrbitControls, renderer, signal:listeners.signal, cleanup, dispose});
    } catch (error) {
      dispose();
      throw error;
    }
  }

  function mountInteractive(ui, model, {THREE, OrbitControls, renderer, signal, cleanup, dispose}) {
    const canvas = renderer.domElement;
    const world = new THREE.Scene();
    const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, .001, 5);
    const controls = new OrbitControls(camera, canvas);
    cleanup.push(() => controls.dispose());
    controls.enablePan = true;
    renderer.domElement.tabIndex = 0;
    controls.listenToKeyEvents(renderer.domElement);
    controls.minZoom = .55;
    controls.maxZoom = 8;
    controls.minPolarAngle = .07;
    controls.maxPolarAngle = Math.PI - .07;
    canvas.setAttribute('role', 'img');
    ui.field.prepend(canvas);
    world.add(model.scene, new THREE.HemisphereLight(0xfff7e9, 0xc0aaa0, 1.6));
    const keyLight = new THREE.DirectionalLight(0xffebdb, 2.2);
    const fill = new THREE.DirectionalLight(0xdfebff, 1.1);
    camera.add(keyLight, fill); world.add(camera);
    keyLight.position.set(-2, 3.4, 3);
    fill.position.set(2, .4, -1.5);
    // Both lights stay with the camera. A separate target at its optical centre
    // keeps the modelling light directional even as the camera orbits.
    const lightTarget = new THREE.Object3D();
    camera.add(lightTarget);
    keyLight.target = fill.target = lightTarget;
    const groups = {}, meshes = {}, bounds = new Map(), materials = new Map(), labels = {};
    cleanup.push(() => { for (const material of materials.values()) material.dispose(); });
    model.scene.updateMatrixWorld(true);
    for (const [key, name] of Object.entries(model.meta.groupNames)) {
      const group = model.scene.getObjectByName(name);
      if (!group) throw new Error('Missing anatomical group ' + name);
      groups[key] = group;
      meshes[key] = [];
      group.traverse(mesh => {
        if (!mesh.isMesh) return;
        const color = tint(mesh.name, key);
        if (!materials.has(color)) materials.set(color, new THREE.MeshStandardMaterial({
          color, roughness: .68, metalness: 0, side: THREE.DoubleSide
        }));
        mesh.material = materials.get(color);
        if (!mesh.geometry.boundingBox) mesh.geometry.computeBoundingBox();
        bounds.set(mesh, mesh.geometry.boundingBox.clone().applyMatrix4(mesh.matrixWorld));
        meshes[key].push(mesh);
      });
      const anchor = meshes[key].find(mesh => organs[key].anchor.test(mesh.name));
      const pos = bounds.get(anchor).getCenter(new THREE.Vector3());
      const line = element('i', 'hra-line', ui.callouts);
      const dot = element('i', 'hra-dot', ui.callouts);
      const tag = element('button', 'hra-label', ui.callouts, organs[key].name);
      tag.type = 'button';
      tag.setAttribute('aria-label', 'Inspect ' + organs[key].name);
      tag.addEventListener('click', () => onSelect(key));
      line.style.color = dot.style.color = organs[key].color;
      labels[key] = {pos, line, dot, tag, side: organs[key].side};
    }

    let selected = 'all', showMeshes = [], width = 1, height = 1, span = 1, ratio = 1;
    const box = new THREE.Box3(), target = new THREE.Vector3(), view = new THREE.Vector3();
    const ndc = new THREE.Vector3(), ray = new THREE.Raycaster();
    function updateLabels() {
      const markers = [];
      for (const entry of Object.values(labels)) {
        ndc.copy(entry.pos).project(camera);
        markers.push({
          ...entry, x: (ndc.x + 1) * width / 2, y: (1 - ndc.y) * height / 2,
          labelHeight: entry.tag.offsetHeight
        });
      }
      for (const side of ['left', 'right']) {
        const list = markers.filter(m => m.side === side).sort((a,b) => a.y-b.y);
        const gap = 4;
        const inset = 26;
        let topLimit = inset;
        let remainingHeight = list.reduce((total, m) => total + m.labelHeight + gap, 0);
        for (const m of list) {
          const left = side === 'left';
          const tagWidth = m.tag.offsetWidth || 62;
          const edge = left ? Math.max(4 + tagWidth, width / 2 - Math.min(width * .22, 157))
            : Math.min(width - tagWidth - 4, width / 2 + Math.min(width * .22, 157));
          // Leave room for labels farther down this side before clamping this one.
          remainingHeight -= m.labelHeight + gap;
          const maxTop = height - inset - m.labelHeight - remainingHeight;
          const top = Math.max(topLimit, Math.min(m.y - m.labelHeight / 2, maxTop));
          const y = top + m.labelHeight / 2;
          m.tag.style.left = (left ? edge - tagWidth : edge) + 'px';
          m.tag.style.top = top + 'px';
          const dx = m.x - edge, dy = m.y - y;
          const offscreen = m.x < 0 || m.x > width || m.y < 0 || m.y > height;
          let endX = m.x, endY = m.y;
          if (offscreen) {
            // Keep the arrow inside the frame on the line to the projected anchor.
            const margin = 7;
            const alongX = dx === 0 ? Infinity : ((dx > 0 ? width - margin : margin) - edge) / dx;
            const alongY = dy === 0 ? Infinity : ((dy > 0 ? height - margin : margin) - y) / dy;
            const along = Math.min(alongX, alongY);
            endX = edge + along * dx;
            endY = y + along * dy;
          }
          m.line.style.left = edge + 'px'; m.line.style.top = y + 'px';
          m.line.style.width = Math.hypot(endX - edge, endY - y) + 'px';
          const angle = Math.atan2(dy, dx);
          m.line.style.transform = 'rotate(' + angle + 'rad)';
          m.dot.style.left = endX + 'px'; m.dot.style.top = endY + 'px';
          m.dot.style.clipPath = offscreen ? 'polygon(0 0,100% 50%,0 100%)' : '';
          m.dot.style.transform = offscreen ? 'rotate(' + angle + 'rad) scale(1.8)' : '';
          topLimit = top + m.labelHeight + gap;
        }
      }
    }
    function draw() {
      if (signal.aborted) return;
      camera.updateMatrixWorld();
      const direction = view.copy(camera.position).sub(controls.target).normalize();
      const angle = Math.round(Math.atan2(direction.x, direction.z) / (Math.PI / 4));
      const names = ['Anterior (front)', 'Left anterior oblique', 'Left lateral', 'Left posterior oblique',
        'Posterior (back)', 'Right posterior oblique', 'Right lateral', 'Right anterior oblique'];
      const horizontal = names[(angle + 8) % 8];
      ui.orientation.textContent = Math.abs(direction.y) > .8
        ? (direction.y > 0 ? 'Superior (above)' : 'Inferior (below)')
        : horizontal + (Math.abs(direction.y) > .32 ? (direction.y > 0 ? ' · from above' : ' · from below') : '');
      const perPixel = span / camera.zoom / height;
      const rule = [.001,.002,.005,.01,.02,.05,.1,.2,.5].filter(n => n / perPixel <= Math.min(width*.16, 78)).at(-1) || .001;
      ui.scaleText.textContent = rule < .01 ? Math.round(rule*1000) + ' mm' : Math.round(rule*100) + ' cm';
      ui.scaleBar.style.width = rule/perPixel + 'px';
      if (selected === 'all') updateLabels();
      renderer.render(world,camera);
    }
    function resize() {
      if (signal.aborted) return;
      const rect = ui.field.getBoundingClientRect();
      if (rect.width < 2 || rect.height < 2) return;
      width = Math.round(rect.width); height = Math.round(rect.height);
      ratio = width / height;
      renderer.setSize(width, height, false);
      const size = box.getSize(new THREE.Vector3());
      // Rotation about the long axis should leave enough space in a portrait panel.
      const across = Math.hypot(size.x, size.z);
      span = Math.max(size.y, across/ratio, .001) * (selected === 'all' ? 1.14 : 1.24);
      camera.top = span/2; camera.bottom = -span/2;
      camera.right = span*ratio/2; camera.left = -camera.right;
      camera.updateProjectionMatrix();
      draw();
    }
    // Several neighbouring surfaces share one material. Swap just the picked mesh.
    const highlight = new THREE.MeshStandardMaterial({
      color: 0x087ca8, roughness: .68, metalness: 0, side: THREE.DoubleSide
    });
    cleanup.push(() => highlight.dispose());
    let picked, original;
    function clearPick() {
      if (picked) picked.material = original;
      picked = original = null;
      ui.readout.hidden = true;
      ui.readout.textContent = '';
    }
    function identify(x, y) {
      ray.setFromCamera(new THREE.Vector2(x, y), camera);
      const hit = ray.intersectObjects(showMeshes, false)[0];
      clearPick();
      if (hit) {
        picked = hit.object;
        original = picked.material;
        picked.material = highlight;
        const name = picked.userData.label || picked.name.replace(/^VH_F_/, '').replaceAll('_', ' ');
        // HRA v1.10 assigns the same label to the two named bladder surfaces.
        const part = /^VH_F_fundus_of_urinary_bladder_(dome|base)$/.exec(picked.name);
        ui.readout.textContent = part ? name + ' (' + part[1] + ')' : name;
        ui.readout.hidden = false;
      }
      draw();
    }
    function frame(part = 0) {
      box.makeEmpty(); showMeshes = [];
      const partMatch = organs[selected]?.parts[part-1]?.[1];
      for (const [key, list] of Object.entries(meshes)) {
        groups[key].visible = selected === 'all' || selected === key;
        for (const mesh of list) {
          const matched = !partMatch || partMatch.test(mesh.name);
          // A source mesh can parent another anatomical surface. Layers hide
          // just this mesh, leaving its child transforms and visibility intact.
          mesh.layers.set(matched ? 0 : 1);
          if (groups[key].visible && matched) {
            box.union(bounds.get(mesh)); showMeshes.push(mesh);
          }
        }
      }
      box.getCenter(target);
      const extent = box.getSize(new THREE.Vector3()).length();
      const initial = selected === 'bladder' && part === 2 ? [0, .65, -1] : forward;
      camera.position.copy(target).addScaledVector(new THREE.Vector3(...initial).normalize(), extent*2.25);
      camera.near = extent*.01; camera.far = extent*6;
      camera.zoom = 1; controls.target.copy(target);
      clearPick();
      ui.callouts.hidden = selected !== 'all'; controls.update(); resize();
    }
    function select(next) {
      if (!keys.includes(next)) return;
      selected = next;
      ui.root.dataset.organKey = next;
      ui.root.dataset.organMode = 'interactive';
      ui.toolbar.hidden = false;
      ui.label.hidden = ui.parts.hidden = next === 'all';
      ui.parts.replaceChildren(new Option('Whole structure', '0'));
      (organs[next]?.parts || []).forEach(([name], i) => ui.parts.add(new Option(name, String(i+1))));
      ui.note.textContent = 'Drag to rotate. Use Pan or two fingers. Tap a part. Enter names the part in the centre.';
      frame(0);
    }
    function snapshot() {
      return {key:selected, part:Number(ui.parts.value), back:camera.position.z < controls.target.z,
        camera:{position:camera.position.toArray(), target:controls.target.toArray(), zoom:camera.zoom}};
    }
    function restore(state) {
      select(state.key);
      ui.parts.value = String(state.part);
      frame(state.part);
      if (state.camera) {
        camera.position.fromArray(state.camera.position);
        controls.target.fromArray(state.camera.target);
        camera.zoom = state.camera.zoom;
        camera.updateProjectionMatrix();
        controls.update();
      } else {
        const startsFromBack = camera.position.z < controls.target.z;
        if (Boolean(state.back) !== startsFromBack) orbit(Math.PI);
      }
      resize();
    }
    function orbit(delta) {
      if (!Number.isFinite(delta)) return;
      view.copy(camera.position).sub(controls.target).applyAxisAngle(new THREE.Vector3(0,1,0), delta);
      camera.position.copy(controls.target).add(view); controls.update();
    }
    const cameraTools=element('div','hra-camera',ui.toolbar);
    function button(text,act){
      const b=element('button','',cameraTools,text);b.type='button';b.onclick=act;return b;
    }
    const panButton=button('Pan',()=>{
      const pan=panButton.getAttribute('aria-pressed')!=='true';
      panButton.setAttribute('aria-pressed',String(pan));
      controls.mouseButtons.LEFT=pan?THREE.MOUSE.PAN:THREE.MOUSE.ROTATE;
      controls.touches.ONE=pan?THREE.TOUCH.PAN:THREE.TOUCH.ROTATE;
    });
    panButton.setAttribute('aria-pressed','false');
    function zoom(factor){
      camera.zoom=Math.max(controls.minZoom,Math.min(controls.maxZoom,camera.zoom*factor));
      camera.updateProjectionMatrix();controls.update();draw();
    }
    button('Zoom out',()=>zoom(1/1.24));
    button('Zoom in',()=>zoom(1.24));
    button('Reset view',()=>frame(Number(ui.parts.value)));
    canvas.setAttribute('aria-label', 'Organ surfaces. Enter selects the surface in the centre. Escape clears it. Arrows pan, Shift and arrows rotate, plus and minus zoom, and Home resets the view.');
    canvas.addEventListener('focus', () => canvas.classList.add('hra-aim'), {signal});
    canvas.addEventListener('keydown',e=>{
      if (e.key.startsWith('Arrow') || e.key === 'Enter') canvas.classList.add('hra-aim');
      if (e.key === 'Enter') identify(0, 0);
      else if (e.key === 'Escape' && picked) { clearPick(); draw(); }
      else if(e.key==='+'||e.key==='=')zoom(1.20);
      else if(e.key==='-')zoom(1/1.20);
      else if(e.key==='Home')frame(Number(ui.parts.value));
      else return;
      e.preventDefault();e.stopPropagation();
    }, {signal});
    const pressedPointers = new Set();
    let press;
    const releasePointer = event => {
      pressedPointers.delete(event.pointerId);
      if (press?.id === event.pointerId) press = undefined;
    };
    const moved = event => Math.hypot(event.clientX - press.x, event.clientY - press.y) > 4;
    canvas.addEventListener('pointerdown', event => {
      canvas.focus({preventScroll:true});
      canvas.classList.remove('hra-aim');
      pressedPointers.add(event.pointerId);
      press = pressedPointers.size === 1 && event.isPrimary && event.button === 0
        ? {id: event.pointerId, type: event.pointerType, x: event.clientX, y: event.clientY}
        : undefined;
    }, {signal});
    canvas.addEventListener('pointermove', event => {
      if (press?.id === event.pointerId && moved(event)) press = undefined;
    }, {signal});
    canvas.addEventListener('lostpointercapture', releasePointer, {signal});
    // A second finger can land on the controls or page while the model has the first finger captured.
    window.addEventListener('pointerdown', event => {
      if (press?.type === 'touch' && event.pointerType === 'touch' && event.pointerId !== press.id) press = undefined;
    }, {signal, capture:true});
    window.addEventListener('pointercancel', releasePointer, {signal});
    window.addEventListener('pointerup', releasePointer, {signal});
    window.addEventListener('blur', () => {
      pressedPointers.clear();
      press = undefined;
    }, {signal});
    canvas.addEventListener('pointerup', e => {
      const pick = press?.id === e.pointerId && pressedPointers.size === 1 && e.button === 0 && !moved(e);
      releasePointer(e);
      if (!pick) return;
      const r = canvas.getBoundingClientRect();
      identify(2*(e.clientX-r.left)/r.width-1, 1-2*(e.clientY-r.top)/r.height);
    }, {signal});
    ui.parts.addEventListener('change', () => frame(Number(ui.parts.value)), {signal});
    controls.addEventListener('change', draw);
    const observer = new ResizeObserver(resize);
    observer.observe(ui.field);
    cleanup.push(() => observer.disconnect());
    const disposeLight = bindInspectionLight(canvas,ui.field,(x,y)=>{
      keyLight.position.set(-2+2.8*x,3.4+2.2*y,3);
      renderer.render(world,camera);
    });
    cleanup.push(disposeLight);
    const interactive = {select, orbit, restore, dispose,
      reset() { frame(Number(ui.parts.value)); }, resize};
    canvas.addEventListener('webglcontextlost', e => {
      e.preventDefault();
      const state = snapshot();
      dispose();
      if (engine === interactive) engine = stills(ui, state, recover);
    }, {once:true, signal});
    select('all');
    return interactive;
  }
}
