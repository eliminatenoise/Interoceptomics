import {readPacket} from './read-packet.js';

// Only an exact, reviewed packet may supply values. The accelerometer and forecast never drive the illustrated avatar.
const packetHash = '48c0ed4e6f6db73a6646680d0682bb635dcff5195578666e3766b1400a6418e2';
const $ = id => document.getElementById(id);
let packet, loading;
let hasSelection = false, wantsOpen = false;

// A wearable can be on the torso even when the diagram shows a leg.
// Share the source row, never rounded values or a time on the diagram's clock.
export function writeWalkingView(view) {
  if (!hasSelection) return;
  view.set('walk-sensor', $('sensor').value);
  view.set('walk-row', $('sample').value);
  view.set('walk-forecast', $('forecast').value);
  if (!wantsOpen) view.set('walk-closed', '1');
}

export function readWalkingView(raw, view) {
  const fields = ['walk-sensor', 'walk-row', 'walk-forecast'];
  if (raw.has('walk-closed')) fields.push('walk-closed');
  if (!fields.every(key => raw.getAll(key).length === 1)) return;
  const row = raw.get('walk-row');
  const available = (id, key) => Array.from($(id).options).some(o => o.value === raw.get(key));
  if (!available('sensor', 'walk-sensor') || !available('forecast', 'walk-forecast') ||
      !/^(0|[1-9]\d*)$/.test(row) || Number(row) > Number($('sample').max) ||
      (raw.has('walk-closed') && raw.get('walk-closed') !== '1')) return;
  for (const key of fields) view.set(key, raw.get(key));
}

export function restoreWalkingView(view, limb) {
  hasSelection = view.has('walk-sensor');
  $('sensor').value = view.get('walk-sensor') ?? limb.replace('-', '_');
  $('sample').value = view.get('walk-row') ?? $('sample').defaultValue;
  $('forecast').value = view.get('walk-forecast') ?? $('forecast').options[0].value;
  setOpen(hasSelection && !view.has('walk-closed'));
}

export function selectWalkingLimb(limb) {
  $('sensor').value = limb.replace('-', '_');
  if (packet) draw();
}

function draw() {
  const sensor = $('sensor');
  const record = packet.examples[sensor.value];
  const index = Number($('sample').value);
  const time = record.input.timestamps_ms[index];
  const lastInput = record.input.timestamps_ms.at(-1);
  const target = record.forecast.target_timestamp_ms;
  const forecast = record.forecast[$('forecast').value];
  const actual = record.measured_target;

  $('sample-ms').textContent = time + ' ms';
  $('sample').setAttribute('aria-valuetext', $('sample-ms').textContent);
  $('sensor-caption').textContent = sensor.selectedOptions[0].textContent + ' · acceleration in the sensor’s original units';
  $('sensor-values').replaceChildren();
  for (const [label, values] of [
    ['History sample at ' + time + ' ms', record.input.samples[index]],
    ['Forecast at ' + target + ' ms (last input at ' + lastInput + ' ms)', forecast],
    ['Measured at ' + target + ' ms', actual],
    ['Size of the miss', actual.map((v, i) => Math.abs(forecast[i] - v))]
  ]) {
    const tr = document.createElement('tr');
    const heading = document.createElement('th');
    heading.scope = 'row';
    heading.textContent = label;
    tr.append(heading);
    for (const value of values) {
      const cell = document.createElement('td');
      cell.textContent = value.toFixed(3);
      tr.append(cell);
    }
    $('sensor-values').append(tr);
  }
}

function setOpen(open) {
  wantsOpen = open;
  const visible = open && !!packet;
  const button = $('open-recording');
  $('sample-panel').hidden = !visible;
  button.textContent = visible ? 'Close the walking recording' : 'Open the walking recording';
  button.setAttribute('aria-expanded', String(visible));
  button.disabled = open && !packet;
  $('sample-status').textContent = '';
  if (visible) draw();
  else if (open && !loading) loading = load();
}

async function load() {
  try {
    packet = await readPacket('walking.json', packetHash);
    // Navigation during verification may have selected another row or closed the panel.
    setOpen(wantsOpen);
  } catch {
    packet = undefined;
    $('sensor-values').replaceChildren();
    if (wantsOpen) {
      setOpen(false);
      $('sample-status').textContent = 'The recording could not be verified. Open the guide through HTTPS or a local server with its original walking.json file.';
    }
  } finally {
    loading = null;
  }
}

$('open-recording').addEventListener('click', () => {
  const button = $('open-recording');
  const hadFocus = document.activeElement === button;
  hasSelection = true;
  setOpen(!wantsOpen);
  // A focused button loses focus while it is disabled for loading; put keyboard focus back afterwards.
  if (hadFocus && loading) loading.then(() => {
    if (document.activeElement === document.body && !button.disabled) button.focus({preventScroll: true});
  });
});
for (const id of ['sensor','forecast','sample']) $(id).addEventListener('input',draw);
