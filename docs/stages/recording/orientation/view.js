import {readPacket} from '../read-packet.js';

const width = 480;
const height = 296;
const padding = 55;
const frameCount = 600;

function smallerAngle(head, travel) {
  const difference = Math.abs(head - travel) % 360;
  return Math.min(difference, 360 - difference);
}

function decodeSession(session, sampleRateHz, lag, minimumDisplacement) {
  const bytes = Uint8Array.from(atob(session.samples), character => character.charCodeAt(0));
  const view = new DataView(bytes.buffer);
  const headOffset = 4 + 2 * (frameCount + lag - 1);
  if (bytes.length !== headOffset + 4 * frameCount || !Number.isSafeInteger(session.firstTick)) {
    throw new Error('Invalid orientation clip encoding');
  }

  const positions = [[view.getInt16(0, true), view.getInt16(2, true)]];
  for (let offset = 4; offset < headOffset; offset += 2) {
    const [x, y] = positions.at(-1);
    positions.push([x + view.getInt8(offset), y + view.getInt8(offset + 1)]);
  }
  const rows = [];
  for (let i = 0; i < frameCount; i++) {
    const [x, y] = positions[i + lag];
    const [earlierX, earlierY] = positions[i];
    const dx = x - earlierX;
    const dy = y - earlierY;
    const travel = Math.hypot(dx, dy) >= minimumDisplacement
      ? (Math.atan2(dy, dx) * 180 / Math.PI + 360) % 360
      : null;
    const time = Math.fround((session.firstTick + i) / sampleRateHz);
    const head = view.getFloat32(headOffset + 4 * i, true);
    if (!Number.isFinite(head) || head < 0 || head >= 360) {
      throw new Error('Invalid recorded head angle');
    }
    rows.push([time, x, y, head, travel]);
  }
  return {id: session.id, label: session.label, examples: session.examples, rows};
}

function prepareClips(packet) {
  if (packet.schema !== 2 || packet.sampleRateHz !== 50 || packet.displacementFrames !== 10 ||
      packet.minimumDisplacement !== 8 || packet.sessions.length !== 2) {
    throw new Error('Unexpected orientation packet');
  }

  let minX = Infinity;
  let minY = Infinity;
  let maxX = -Infinity;
  let maxY = -Infinity;
  const sessions = packet.sessions.map(session => decodeSession(session, packet.sampleRateHz,
    packet.displacementFrames, packet.minimumDisplacement));
  for (const {rows} of sessions) {
    for (const [, x, y] of rows) {
      minX = Math.min(minX, x);
      maxX = Math.max(maxX, x);
      minY = Math.min(minY, y);
      maxY = Math.max(maxY, y);
    }
  }

  // One scale for both axes and both clips. SVG Y increases down the page.
  const scale = Math.min((width - 2 * padding) / Math.max(1, maxX - minX),
    (height - 2 * padding) / Math.max(1, maxY - minY));
  const centerX = (minX + maxX) / 2;
  const centerY = (minY + maxY) / 2;

  return sessions.map(session => {
    const points = session.rows.map(([, x, y]) => [
      (width / 2 + (x - centerX) * scale).toFixed(3),
      (height / 2 - (y - centerY) * scale).toFixed(3)
    ]);
    // Round-capped, disconnected marks show only sampled positions.
    const trail = points.map(([x, y]) => `M${x},${y}h0`).join('');
    return {...session, points, trail};
  });
}

export function mountOrientation(host, expectedSha256) {
  host.classList.add('orientation-player');
  host.innerHTML = `
    <p id="orientation-status" role="status" hidden></p>
    <button id="orientation-retry" type="button" hidden>Try again</button>
    <div id="orientation-data" hidden>
      <div class="orientation-controls">
        <div>
          <label for="orientation-session">Session</label>
          <select id="orientation-session"></select>
        </div>
        <button id="orientation-play" type="button">Play</button>
        <div class="orientation-timeline">
          <label for="orientation-frame">Camera frame</label>
          <span id="orientation-time"></span>
          <input type="range" id="orientation-frame" min="0" max="599" step="1" value="0">
        </div>
      </div>
      <div class="orientation-view">
        <figure class="orientation-plot">
          <svg viewBox="0 0 ${width} ${height}" role="img"
               aria-label="Camera positions for the whole clip, with arrows at the selected frame.">
            <path id="orientation-trail" class="orientation-trail"></path>
            <g id="orientation-marker">
              <g id="orientation-travel-arrow" class="orientation-travel-arrow">
                <path d="M0 0H42" class="orientation-travel-shaft"></path>
                <path d="M48 0L39 -5V5Z" class="orientation-arrow-tip"></path>
              </g>
              <g id="orientation-head-arrow" class="orientation-head-arrow">
                <path d="M0 0H25"></path>
                <path d="M30 0L21 -5V5Z" class="orientation-arrow-tip"></path>
              </g>
              <circle class="orientation-dot" r="4.5"></circle>
            </g>
          </svg>
          <figcaption>
            <ul class="orientation-key">
              <li><span class="orientation-key-trail" aria-hidden="true"></span>Camera positions</li>
              <li><span class="orientation-key-dot" aria-hidden="true"></span>Selected position</li>
              <li><span class="orientation-key-head" aria-hidden="true"></span>Head angle (solid)</li>
              <li><span class="orientation-key-travel" aria-hidden="true"></span>Travel angle (dashed)</li>
            </ul>
          </figcaption>
        </figure>
        <div class="orientation-readout">
          <dl>
            <div><dt>Recorded head angle</dt><dd id="orientation-head"></dd></div>
            <div><dt>Travel angle</dt><dd id="orientation-travel"></dd></div>
            <div><dt>Smaller angle between arrows</dt><dd id="orientation-separation"></dd></div>
          </dl>
          <p id="orientation-little-travel" hidden>The recorded position changed too little over 0.20 s to show a travel direction.</p>
        </div>
      </div>
      <div id="orientation-examples" role="group" aria-labelledby="orientation-examples-label">
        <p id="orientation-examples-label">Jump to a frame</p>
        <div class="orientation-examples">
          <button type="button" id="orientation-example-near">At most 20° apart</button>
          <button type="button" id="orientation-example-different">At least 90° apart</button>
          <button type="button" id="orientation-example-littleTravel">Little change in position</button>
        </div>
      </div>
    </div>`;

  const find = name => host.querySelector(`#orientation-${name}`);
  const status = find('status');
  const retry = find('retry');
  const session = find('session');
  const play = find('play');
  const slider = find('frame');
  const time = find('time');
  const trail = find('trail');
  const marker = find('marker');
  const headArrow = find('head-arrow');
  const travelArrow = find('travel-arrow');
  const headAngle = find('head');
  const travelAngle = find('travel');
  const separation = find('separation');
  const littleTravel = find('little-travel');
  const exampleGroup = find('examples');
  const examples = ['near', 'different', 'littleTravel'].map(key => [key, find(`example-${key}`)]);

  let state = 'idle';
  let active = false;
  let clips;
  let clip;
  let sampleRate;
  let frame = 0;
  let request = null;
  let requestedSelection = null;

  function showFrame(index) {
    frame = index;
    const [second, , , head, travel] = clip.rows[frame];
    const [x, y] = clip.points[frame];
    const displaySecond = second.toFixed(2);
    slider.value = String(frame);
    slider.setAttribute('aria-valuetext', `${displaySecond} seconds on the session clock`);
    time.textContent = `${displaySecond} s on the session clock`;
    marker.setAttribute('transform', `translate(${x} ${y})`);
    headArrow.setAttribute('transform', `rotate(${-head})`);
    headAngle.textContent = `${head.toFixed(1)}°`;

    const hasTravel = travel !== null;
    travelArrow.classList.toggle('orientation-no-arrow', !hasTravel);
    if (hasTravel) travelArrow.setAttribute('transform', `rotate(${-travel})`);
    travelAngle.textContent = hasTravel ? `${travel.toFixed(1)}°` : 'Unavailable';
    separation.textContent = hasTravel ? `${smallerAngle(head, travel).toFixed(1)}°` : 'Unavailable';
    littleTravel.hidden = hasTravel;
  }

  function pause() {
    if (request !== null) cancelAnimationFrame(request);
    request = null;
    play.textContent = 'Play';
  }

  function exampleIndex(key) {
    const index = clip.examples?.[key];
    if (!Number.isInteger(index) || index < 0 || index >= clip.rows.length) return null;
    const [, , , head, travel] = clip.rows[index];
    if (key === 'littleTravel') return travel === null ? index : null;
    if (travel === null) return null;
    const angle = smallerAngle(head, travel);
    const eligible = key === 'near' ? angle <= 20 : angle >= 90;
    return eligible ? index : null;
  }

  function selectClip(firstFrame = 0) {
    pause();
    clip = clips[session.selectedIndex];
    trail.setAttribute('d', clip.trail);
    for (const [key, button] of examples) button.hidden = exampleIndex(key) === null;
    exampleGroup.hidden = examples.every(([, button]) => button.hidden);
    showFrame(firstFrame);
  }

  function applyRequestedSelection() {
    const selection = requestedSelection;
    const index = selection ? clips.findIndex(item => item.id === selection.session) : -1;
    session.selectedIndex = index < 0 ? 0 : index;
    selectClip(index < 0 ? 0 : selection.frame);
    requestedSelection = null;
  }

  function togglePlay() {
    if (request !== null) {
      pause();
      return;
    }
    if (!active || !clip) return;
    const last = clip.rows.length - 1;
    if (frame === last) showFrame(0);
    const startFrame = frame;
    const startTime = performance.now();
    play.textContent = 'Pause';

    function step(timestamp) {
      const elapsed = Math.max(0, timestamp - startTime);
      const index = Math.min(last, startFrame + Math.floor(elapsed * sampleRate / 1000));
      if (index !== frame) showFrame(index);
      if (index === last) pause();
      else request = requestAnimationFrame(step);
    }

    request = requestAnimationFrame(step);
  }

  async function load() {
    if (state === 'loading' || state === 'ready') return;
    state = 'loading';
    status.hidden = false;
    status.textContent = 'Loading the orientation recording…';
    retry.hidden = true;
    try {
      const packet = await readPacket('./orientation/packet.json', expectedSha256);
      clips = prepareClips(packet);
      sampleRate = packet.sampleRateHz;
      session.replaceChildren(...clips.map(({label, id}) => new Option(label, id)));
      applyRequestedSelection();
      find('data').hidden = false;
      status.hidden = true;
      status.textContent = '';
      state = 'ready';
    } catch {
      status.textContent = 'The guide could not verify this recording. Open the guide with its launcher or over HTTPS, then try again.';
      retry.hidden = false;
      state = 'failed';
    }
  }

  session.addEventListener('change', () => selectClip());
  play.addEventListener('click', togglePlay);
  slider.addEventListener('input', () => {
    pause();
    showFrame(Number(slider.value));
  });
  for (const [key, button] of examples) {
    button.addEventListener('click', () => {
      const index = exampleIndex(key);
      if (index === null) return;
      pause();
      showFrame(index);
    });
  }
  retry.addEventListener('click', load);
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) pause();
  });

  return {
    writeSelection(view) {
      if (!active) return;
      const selected = clip ? {session: clip.id, frame} : requestedSelection;
      if (selected) {
        view.set('orientation-session', selected.session);
        view.set('orientation-frame', String(selected.frame));
      }
    },
    setActive(nextActive, view) {
      active = nextActive;
      requestedSelection = null;
      if (!active) {
        pause();
        return;
      }
      const sessionId = view.get('orientation-session');
      const rawFrame = view.get('orientation-frame');
      if (sessionId !== null || rawFrame !== null) {
        if (sessionId && /^\d{1,3}$/.test(rawFrame) && Number(rawFrame) < frameCount) {
          requestedSelection = {session: sessionId, frame: Number(rawFrame)};
        }
        if (state === 'ready') applyRequestedSelection();
      }
      if (state === 'idle') load();
    }
  };
}
