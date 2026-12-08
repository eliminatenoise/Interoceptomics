// The light changes independently of the camera and the source surface.
export function bindInspectionLight(canvas, host, illuminate) {
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const label = document.createElement('label');
  label.className = 'atlas-inspection-light';
  const toggle = document.createElement('input');
  toggle.type = 'checkbox';
  toggle.checked = !reduced.matches;
  label.append(toggle, ' Sweep light');
  label.title = 'Point at the surface to place the light. Turn on the sweep to move it slowly.';
  host.append(label);
  if (!document.querySelector('link[data-inspection-light]')) {
    const sheet = document.createElement('link');
    sheet.rel = 'stylesheet';
    sheet.href = new URL('./inspection-light.css', import.meta.url);
    sheet.dataset.inspectionLight = '';
    document.head.append(sheet);
  }

  const events = new AbortController();
  const options = {signal: events.signal};
  let visible = false, contextLost = false, pointer = null, frame = 0, timer = 0, phase = 0;
  let previous = 0;
  function clear() {
    clearTimeout(timer);
    cancelAnimationFrame(frame);
    timer = frame = 0;
  }
  function requestDraw() {
    clearTimeout(timer);
    if (!frame && visible && !contextLost && !document.hidden) frame = requestAnimationFrame(draw);
  }
  function draw(now) {
    frame = 0;
    if (!visible || contextLost || document.hidden) return;
    if (pointer) {
      illuminate(pointer[0], pointer[1]);
      return;
    }
    if (!toggle.checked) {
      illuminate(0, 0);
      return;
    }
    phase += previous ? Math.min(now - previous, 600) * 0.00032 : 0;
    previous = now;
    illuminate(Math.sin(phase), 0.45 * Math.sin(phase * 2));
    // Lighting needs only a few frames a second. Orbiting keeps its own redraws.
    timer = setTimeout(requestDraw, 175);
  }
  function resume() {
    clear();
    previous = 0;
    requestDraw();
  }
  function place(event) {
    const bounds = canvas.getBoundingClientRect();
    if (!bounds.width || !bounds.height) return;
    pointer = [
      Math.max(-1, Math.min(1, 2 * (event.clientX - bounds.left) / bounds.width - 1)),
      Math.max(-1, Math.min(1, 1 - 2 * (event.clientY - bounds.top) / bounds.height)),
    ];
    requestDraw();
  }
  function release() { pointer = null; resume(); }
  const observer = new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    resume();
  });
  observer.observe(canvas);
  canvas.addEventListener('pointermove', place, options);
  canvas.addEventListener('pointerdown', place, options);
  canvas.addEventListener('pointerleave', release, options);
  canvas.addEventListener('pointercancel', release, options);
  toggle.addEventListener('change', release, options);
  reduced.addEventListener('change', () => { toggle.checked = !reduced.matches; release(); }, options);
  document.addEventListener('visibilitychange', resume, options);
  function dispose() {
    clear();
    observer.disconnect();
    events.abort();
    label.remove();
  }
  canvas.addEventListener('webglcontextlost', () => {
    contextLost = true;
    clear();
  }, options);
  canvas.addEventListener('webglcontextrestored', () => {
    contextLost = false;
    resume();
  }, options);
  window.addEventListener('pagehide', event => {
    if (!event.persisted) dispose();
  }, options);
  return dispose;
}
