import {bindStudyCamera} from '../../../study-camera.mjs';
import { readPacket } from '../read-packet.js';
import { DEFAULT_VIEW, prepareClip } from '../spatial-recording.mjs';
import { drawFrame } from '../spatial-view.mjs';

const SAMPLE_IDS = ['level', 'heel', 'toe', 'step-up', 'step-down'];
const FORECASTS = [
  { key: 'forceOnly', id: 'force-only', label: 'Force only' },
  { key: 'fixedBlend', id: 'fixed', label: 'Fixed blend' },
  { key: 'adaptiveBlend', id: 'adaptive', label: 'Adaptive blend' },
];
const TREADMILL_FORECASTS = [
  { key: 'forecast_N_s', id: 'switch', label: 'Force Switch' },
  { key: 'recurrentGaitrecNs', id: 'recurrent-gaitrec', label: 'Recurrent, GaitRec' },
  { key: 'recurrentMixedNs', id: 'recurrent-mixed', label: 'Recurrent, GaitRec and Lencioni' },
  { key: 'hold_N_s', id: 'hold', label: 'Hold steady' },
  { key: 'trend_N_s', id: 'trend', label: 'Recent trend' },
];
const METHOD_LABELS = {
  recent_trend: 'the recent trend',
  hold_steady: 'the last available average',
  mixed_activity: 'a trained model',
};
const PLAYBACK_RATE = .25;

const markup = treadmill => `
  <p id="ns-floor-status" role="status" class="activity-note"></p>
  <div data-floor-content hidden>
    <p class="floor-lead">Choose a recorded step. Play it at quarter speed or move through it one frame at a time.</p>
    <div class="floor-layout">
      <div class="floor-movement">
        <div class="floor-choose">
          <label for="ns-floor-recording">Recording</label>
          <select id="ns-floor-recording"></select>
        </div>
        <figure class="floor-figure">
          <canvas id="ns-floor-canvas" role="img"
            aria-label="Three-dimensional view of measured body markers"
            aria-describedby="ns-floor-marker-key"></canvas>
          <figcaption id="ns-floor-marker-key">
            <span class="floor-key left">Left markers</span>
            <span class="floor-key right">Right markers</span>
            <span id="ns-floor-support"></span>
            <span id="ns-floor-marker-count"></span>
          </figcaption>
        </figure>
        <div class="floor-timeline">
          <div class="floor-controls">
            <button type="button" id="ns-floor-play">Play at quarter speed</button>
            <button type="button" id="ns-floor-forecast-time">Jump to forecast</button>
          </div>
          <div class="floor-time">
            <label for="ns-floor-time">Recording time</label>
            <output id="ns-floor-clock" for="ns-floor-time" aria-live="off"></output>
            <input id="ns-floor-time" type="range" aria-describedby="ns-floor-time-note">
          </div>
          <p id="ns-floor-time-note" class="activity-note">${treadmill ? 'The range covers 160 ms before the forecast through 100 ms after it. Each step moves one recorded frame (about 6.7 ms).' : 'The range covers 80–340 ms. Each step selects a recorded frame 5 ms apart.'}</p>
        </div>
        <div class="floor-view">
          <label for="ns-floor-yaw">Turn view
            <input id="ns-floor-yaw" type="range" min="-180" max="180" step="1">
          </label>
          <label for="ns-floor-pitch">Tilt view
            <input id="ns-floor-pitch" type="range" min="-75" max="75" step="1">
          </label>
          <button type="button" id="ns-floor-reset">Reset view</button>
        </div>
      </div>
      <section class="floor-results" aria-labelledby="ns-floor-result-title">
        <div class="floor-frame-reading">
          <h3>Upward force at this frame</h3>
          <output id="ns-floor-force" for="ns-floor-time ns-floor-reveal" aria-live="off"></output>
        </div>
        <fieldset class="floor-gap">
          <legend>Force readings for the forecast</legend>
          <label for="ns-floor-gap-0">
            <input id="ns-floor-gap-0" type="radio" name="ns-floor-gap" value="0">
            <span>Available up to forecast</span>
          </label>
          <label for="ns-floor-gap-80">
            <input id="ns-floor-gap-80" type="radio" name="ns-floor-gap" value="80" checked>
            <span>Last 80 ms missing</span>
          </label>
        </fieldset>
        <h3 id="ns-floor-result-title">${treadmill ? 'Forecasts at 0 ms' : 'Saved forecasts at 240 ms'}</h3>
        <p class="activity-note">Upward impulse over the next 100 ms, in newton-seconds (N·s).</p>
        <dl class="floor-numbers">
          ${(treadmill ? TREADMILL_FORECASTS : FORECASTS).map(({id, label}) => `
            <div>
              <dt>${label}</dt>
              <dd>
                <span id="ns-floor-${id}"></span>
                ${treadmill ? `<small id="ns-floor-${id}-error" class="floor-forecast-error" hidden></small>` : ''}
              </dd>
            </div>`).join('')}
        </dl>
        ${treadmill ? `<p id="ns-floor-method" class="activity-note"></p>
        <p id="ns-floor-recurrent-method" class="activity-note"></p>` : ''}
        <div class="floor-outcome">
          <h3>Measured impulse</h3>
          <output id="ns-floor-measured" for="ns-floor-reveal" aria-live="off"></output>
          <button type="button" id="ns-floor-reveal"
            aria-controls="ns-floor-measured ns-floor-force">Reveal measured impulse</button>
        </div>
      </section>
    </div>
    <details class="floor-notes">
      <summary>Measurements and sources</summary>
      ${treadmill ? `<p>The dots track markers recorded by cameras. The lines help show the pose. The outlines show the two plates inside the treadmill. The highlighted plate supplies the force readings.</p>
      <p>The cameras recorded 150 frames per second and the plates recorded 300 force readings per second on the same clock. Zero marks the forecast time. The force shown at each frame is the first of the two readings for that frame. Impulse adds up force over time. The measured impulse uses the 30 force readings beginning at zero.</p>
      <p>Force Switch uses only the earlier force readings. It uses the recent trend with a full history. With the 80 ms gap it holds the last available average when it is below 20 N and uses a trained model at 20 N or above. The 80 ms gap stays hidden when you reveal the measured impulse and the force from zero onward.</p>
      <p>Both recurrent models use the same earlier force readings. Each pass runs the same model again on its updated summary of those readings. Below 20 N at the last available average, both hold steady. Otherwise they make six passes with all readings or three when the last 80 ms are missing.</p>
      <p>Reveal the measured impulse to see the absolute error for each forecast. The three treadmill clips show individual comparisons. On the separate Gutenberg walking test, the validation-selected model had higher errors with the 80 ms gap when earlier force was rising or steady.</p>
      <p id="ns-floor-excerpt" class="activity-note"></p>` : `<p>The dots are positions recorded by cameras. The lines help show the pose. The ring marks the supporting toe. In Step down the right cheek marker is absent from the excerpt.</p>
      <p>Each displayed force sample shares a timestamp with its camera frame. Z points up in this view. The force is in newtons (N). Impulse adds up force over time. The measured impulse uses the 100 ms immediately after the forecast time.</p>
      <p>The forecasts use force or force with muscle activity. The marker positions are shown for comparison and were excluded from forecast inputs. With the simulated gap, the force readings from 160 ms up to 240 ms stay hidden. Revealing the measured impulse also reveals force from 240 ms onward.</p>`}
      <p class="floor-links">
        <a id="ns-floor-recording-link" target="_blank" rel="noopener">${treadmill ? 'Source recordings' : 'Original recording'}</a>
        <a id="ns-floor-study-link" target="_blank" rel="noopener">${treadmill ? 'Fukuchi et al. (2018)' : 'Lencioni et al. (2019)'}</a>
        ${treadmill ? '' : '<a id="ns-floor-dataset-link" target="_blank" rel="noopener">Dataset</a>'}
        <a id="ns-floor-forecast-link" target="_blank" rel="noopener">${treadmill ? 'Force Switch' : 'Floor Force Forecasts'}</a>
        ${treadmill ? `<a id="ns-floor-recurrent-link" target="_blank" rel="noopener">Recurrent forecast study</a>
        <a id="ns-floor-license-link" target="_blank" rel="noopener">Data licence</a>` : ''}
      </p>
    </details>
  </div>`;

function preparePacket(packet) {
  const { schema, startMs, stepMs, issueMs, markers, connections, samples, sources } = packet;
  if (schema !== 1 || startMs !== 80 || stepMs !== 5 || issueMs !== 240 ||
      !Array.isArray(markers) || !markers.includes('RTOE') || !markers.includes('LTOE') ||
      markers.some(label => typeof label !== 'string' || !label) ||
      new Set(markers).size !== markers.length ||
      !Array.isArray(connections) || connections.some(path =>
        !Array.isArray(path) || path.length < 2 || path.some(label => !markers.includes(label))) ||
      !Array.isArray(samples) || samples.length !== SAMPLE_IDS.length ||
      new Set(samples.map(sample => sample.id)).size !== SAMPLE_IDS.length ||
      samples.some(sample => !SAMPLE_IDS.includes(sample.id))) {
    throw new Error('Invalid recorded steps packet');
  }

  const prepared = samples.map(sample => {
    if (typeof sample.label !== 'string' || !sample.label ||
        !['left', 'right'].includes(sample.supportSide) || !Number.isFinite(sample.measuredNs) ||
        !Array.isArray(sample.frames) || sample.frames.length !== 53 ||
        !Array.isArray(sample.forceN) || sample.forceN.length !== sample.frames.length ||
        !sample.forceN.every(Number.isFinite) ||
        !Array.isArray(sample.forecasts) || sample.forecasts.length !== 2 ||
        ![0, 80].every(gap => sample.forecasts.some(forecast => forecast.gapMs === gap &&
          FORECASTS.every(({ key }) => Number.isFinite(forecast[key]))))) {
      throw new Error('Invalid recorded step');
    }
    const toe = sample.supportSide === 'right' ? 'RTOE' : 'LTOE';
    return {
      ...sample,
      model: prepareClip({ frames: sample.frames, markers }, connections),
      selected: markers.indexOf(toe),
    };
  });
  return { startMs, stepMs, issueMs, sources, samples: prepared };
}

function addLink(anchor, address) {
  try {
    const url = new URL(address);
    if (url.protocol === 'https:') {
      anchor.href = url.href;
      anchor.hidden = false;
      return;
    }
  } catch {
    // Source links are optional for replay.
  }
  anchor.hidden = true;
}

export function bindFloorForce(panel, expectedSha256, source = 'walking') {
  const treadmill = source === 'treadmill';
  const doc = panel.ownerDocument;
  const win = doc.defaultView;
  const events = new win.AbortController();
  const listen = (node, type, listener) => node.addEventListener(type, listener, { signal: events.signal });

  panel.innerHTML = markup(treadmill);
  const get = id => panel.querySelector('#ns-floor-' + id);
  const body = panel.querySelector('[data-floor-content]');
  const status = get('status');
  const chooser = get('recording');
  const canvas = get('canvas');
  const seek = get('time');
  const clock = get('clock');
  const force = get('force');
  const measured = get('measured');
  const count = get('marker-count');
  const play = get('play');
  const reveal = get('reveal');
  const yaw = get('yaw');
  const pitch = get('pitch');
  const gap0 = get('gap-0');
  const gap80 = get('gap-80');
  const method = get('method');
  const recurrentMethod = get('recurrent-method');
  const values = (treadmill ? TREADMILL_FORECASTS : FORECASTS).map(({ key, id }) => ({
    key, node: get(id), error: treadmill ? get(id + '-error') : null,
  }));

  let packet, pending, sample;
  let active = false, disposed = false, request = 0;
  let current = () => false;
  let width = 0, height = 0, index = 0, animation = 0;
  let resultVisible = false;

  const canDisplay = () => active && !disposed && current();
  const issueIndex = () => Math.round((packet.issueMs - packet.startMs) / packet.stepMs);
  const frameTime = () => packet.issueMs + packet.stepMs * (index - issueIndex());
  const setText = (node, text) => {
    if (node.textContent !== text) node.textContent = text;
  };

  const camera=bindStudyCamera(canvas,{
    rotate(x,y){adjust(x*180/Math.PI,y*180/Math.PI);},
    rotateDrag(x,y){adjust(x*.65,-y*.48);},
    resetView(){yaw.value=DEFAULT_VIEW.yaw;pitch.value=DEFAULT_VIEW.pitch;},
    draw:setView
  });
  function adjust(dx,dy){
    yaw.value=((Number(yaw.value)+dx+540)%360)-180;
    pitch.value=Math.max(-75,Math.min(75,Number(pitch.value)+dy));
  }
  function draw() {
    if (!sample || !canDisplay()) return;
    drawFrame(canvas, sample.model, index, {
      width,
      height,
      dpr: Math.min(2, win.devicePixelRatio || 1),
      yaw: Number(yaw.value),
      pitch: Number(pitch.value),camera,
      follow: false,
      lines: true,
      selected: sample.selected,
    });
  }

  function renderForce(time) {
    if (gap80.checked && time >= packet.issueMs - 80 && time < packet.issueMs) {
      setText(force, 'Unavailable in simulated gap');
      return;
    }
    if (time >= packet.issueMs && !resultVisible) {
      setText(force, 'Hidden until reveal');
      return;
    }
    setText(force, sample.forceN[index].toFixed(1) + ' N');
  }

  function renderFrame() {
    const time = frameTime();
    seek.value = String(treadmill ? index : time);
    const atForecast = index === issueIndex();
    const shownTime = treadmill ? Number(time.toFixed(1)) : time;
    seek.setAttribute('aria-valuetext', shownTime + ' milliseconds' + (atForecast ? ', forecast time' : ''));
    setText(clock, shownTime + ' ms' + (atForecast ? ' · Forecast time' : ''));
    const row = sample.frames[index];
    setText(count, row.filter(Boolean).length + ' of ' + row.length + ' markers visible');
    renderForce(time);
    draw();
  }

  function renderForecast() {
    const gap = gap80.checked ? 80 : 0;
    const forecast = sample.forecasts.find(item => item.gapMs === gap);
    for (const { key, node, error } of values) {
      setText(node, forecast[key].toFixed(2) + ' N·s');
      if (error) {
        error.hidden = !resultVisible;
        setText(error, resultVisible ? Math.abs(forecast[key] - sample.measuredNs).toFixed(2) + ' N·s error' : '');
      }
    }
    if (method) {
      setText(method, 'Force Switch uses ' + METHOD_LABELS[forecast.method] + '.');
      const description = forecast.recurrentMethod === 'hold_steady'
        ? 'Both recurrent models hold the last available average.'
        : `Both recurrent models use ${forecast.recurrentPasses} passes.`;
      setText(recurrentMethod, description);
    }
    setText(measured, resultVisible ? sample.measuredNs.toFixed(2) + ' N·s' : 'Hidden');
    setText(reveal, resultVisible ? 'Hide measured impulse' : 'Reveal measured impulse');
    renderForce(frameTime());
  }

  function stop() {
    if (animation) win.cancelAnimationFrame(animation);
    animation = 0;
    setText(play, 'Play at quarter speed');
  }

  function setView() {
    yaw.setAttribute('aria-valuetext', yaw.value + ' degrees');
    pitch.setAttribute('aria-valuetext', pitch.value + ' degrees');
    draw();
  }

  function resetView() { camera.reset(); }

  function selectSample(announce) {
    stop();
    sample = packet.samples.find(entry => entry.id === chooser.value);
    if (!sample) return;
    index = 0;
    resultVisible = false;
    const last = sample.frames.length - 1;
    seek.max = String(treadmill ? last : packet.startMs + packet.stepMs * last);
    if (treadmill) {
      const plate = sample.plateIndex === 0 ? 'A' : 'B';
      const sourceTime = Math.round(sample.issueFrame * packet.stepMs);
      setText(get('support'), 'Highlighted plate ' + plate);
      setText(get('excerpt'), sample.sourceFile + ', plate ' + plate + '. The forecast begins at ' + sourceTime + ' ms on the source recording clock.');
      addLink(get('recording-link'), packet.sources.dataset);
    } else {
      setText(get('support'), 'Ring around the ' + sample.supportSide + ' supporting toe');
      addLink(get('recording-link'), 'https://doi.org/' + sample.recordingDoi);
    }
    renderForecast();
    renderFrame();
    setText(status, announce ? sample.label + '. Measured impulse hidden.' : '');
  }

  function togglePlayback() {
    if (!sample || !canDisplay()) return;
    if (animation) {
      stop();
      return;
    }
    const last = sample.frames.length - 1;
    if (index === last) {
      index = 0;
      renderFrame();
    }
    const from = index;
    const startedAt = win.performance.now();
    function advance(now) {
      if (!canDisplay()) {
        stop();
        return;
      }
      const next = Math.min(last, from + Math.floor((now - startedAt) * PLAYBACK_RATE / packet.stepMs));
      if (next !== index) {
        index = next;
        renderFrame();
      }
      if (index === last) stop();
      else animation = win.requestAnimationFrame(advance);
    }
    setText(play, 'Pause replay');
    animation = win.requestAnimationFrame(advance);
  }

  function load() {
    if (!pending) {
      const path = treadmill ? './treadmill-switch/data.json' : './floor-force/data.json';
      pending = readPacket(path, expectedSha256)
        .then(async data => {
          if (!treadmill) return preparePacket(data);
          const { prepareTreadmill } = await import('../treadmill-switch/prepare.mjs');
          return prepareTreadmill(data);
        })
        .catch(error => {
          pending = undefined;
          throw error;
        });
    }
    return pending;
  }

  function resize() {
    ({ width, height } = canvas.getBoundingClientRect());
    draw();
  }

  async function show(isCurrent) {
    if (disposed || !isCurrent()) return false;
    const token = ++request;
    current = isCurrent;
    active = true;
    stop();
    if (packet) {
      resize();
      return true;
    }
    setText(status, 'Loading recorded steps…');
    try {
      const loaded = await load();
      if (token !== request || !canDisplay()) return false;
      packet = loaded;
      chooser.replaceChildren(...packet.samples.map(entry => new win.Option(entry.label, entry.id)));
      seek.min = String(treadmill ? 0 : packet.startMs);
      seek.step = String(treadmill ? 1 : packet.stepMs);
      addLink(get('study-link'), packet.sources?.study);
      if (!treadmill) addLink(get('dataset-link'), packet.sources?.dataset);
      addLink(get('forecast-link'), packet.sources?.forecast);
      if (treadmill) {
        addLink(get('recurrent-link'), packet.sources?.recurrent);
        addLink(get('license-link'), packet.sources?.license);
      }
      body.hidden = false;
      resetView();
      selectSample(false);
      resize();
      return true;
    } catch {
      if (token === request && canDisplay()) setText(status, 'The recording could not be opened or verified.');
      return false;
    }
  }

  function hide() {
    active = false;
    request++;
    stop();
  }

  function changeGap() {
    resultVisible = false;
    renderForecast();
    setText(status, (gap80.checked ? '80 ms force gap.' : 'Full force history.') + ' Measured impulse hidden.');
  }

  listen(chooser, 'change', () => selectSample(true));
  listen(seek, 'input', () => {
    stop();
    index = treadmill ? Number(seek.value) : (Number(seek.value) - packet.startMs) / packet.stepMs;
    renderFrame();
  });
  listen(play, 'click', togglePlayback);
  listen(get('forecast-time'), 'click', () => {
    stop();
    index = issueIndex();
    renderFrame();
    setText(status, 'Forecast at ' + packet.issueMs + ' milliseconds.');
  });
  listen(reveal, 'click', () => {
    resultVisible = !resultVisible;
    renderForecast();
    setText(status, resultVisible ? 'Measured impulse ' + measured.textContent + '.' : 'Measured impulse hidden.');
  });
  listen(gap0, 'change', changeGap);
  listen(gap80, 'change', changeGap);
  listen(yaw, 'input', setView);
  listen(pitch, 'input', setView);
  listen(get('reset'), 'click', resetView);
  listen(win, 'blur', stop);
  listen(doc, 'visibilitychange', () => {
    if (doc.hidden) stop();
  });

  const observer = win.ResizeObserver ? new win.ResizeObserver(resize) : null;
  if (observer) observer.observe(canvas);
  else listen(win, 'resize', resize);

  return {
    show,
    hide,
    dispose() {
      hide();
      disposed = true;
      events.abort();
      observer?.disconnect();
      panel.replaceChildren();
    },
  };
}
