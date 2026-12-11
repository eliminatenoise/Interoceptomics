(() => {
  const data = JSON.parse(document.getElementById('study-data').textContent);
  const field = id => document.getElementById(id);
  const slider = field('issue');
  const radio = [...document.querySelectorAll('input[name="method"]')];
  const gate = document.querySelector('.gate-track');
  const gateScale = Math.max(data.typical_threshold, data.typical_reduction) * 1.25;
  gate.style.setProperty('--observed', (100 * data.typical_reduction / gateScale) + '%');
  gate.style.setProperty('--required', (100 * data.typical_threshold / gateScale) + '%');
  field('local-share-note').hidden = !['127.0.0.1', 'localhost', '[::1]'].includes(location.hostname);
  const descriptions = {
    repeat: 'Carries the last detected interval forward unchanged.',
    heart: 'Uses recent heartbeats and how their timing has changed.',
    belt: 'Uses recent heartbeats and measurements of chest motion.',
  };
  const seconds = value => value.toFixed(2) + ' s';
  const firstSecond = 30;
  const lastSecond = 44;
  const span = lastSecond - firstSecond;
  const position = value => (value - firstSecond) * 100 / span + '%';
  // A teaching example for the interval definition, stored apart from study results.
  const exampleBeats = [29.75, 30.56, 31.32, 32.10, 32.95, 33.75, 34.60, 35.42, 36.12,
    36.96, 37.83, 38.66, 39.42, 40.24, 41.02, 41.82, 42.60];
  for (const beat of exampleBeats) {
    if (beat < firstSecond || beat > lastSecond) continue;
    const marker = document.createElement('i');
    marker.className = 'beat-dot';
    marker.style.left = position(beat);
    field('example-beats').append(marker);
  }

  function place(interval, start, end) {
    interval.style.left = position(start);
    interval.style.width = (end - start) * 100 / span + '%';
  }

  function showClock() {
    const t = slider.valueAsNumber;
    const cutoff = t - data.guard_seconds;
    const target = t + data.horizon_seconds;
    field('cutoff').value = seconds(cutoff);
    field('issue-value').value = seconds(t);
    field('target').value = seconds(target);
    slider.setAttribute('aria-valuetext', seconds(t) + ' from the start of the recording');
    place(field('eligible-track'), firstSecond, cutoff);
    place(field('gap-track'), cutoff, t);
    place(field('horizon-track'), t, target);
    field('cutoff-mark').style.left = position(cutoff);
    field('issue-mark').style.left = position(t);
    field('target-mark').style.left = position(target);
    const next = exampleBeats.findIndex(beat => beat > target);
    const first = exampleBeats[next - 1], last = exampleBeats[next];
    place(field('example-target'), first, last);
    field('example-time').style.left = position(target);
    field('example-period').value = `${seconds(target)} lies between beats at ${seconds(first)} and ${seconds(last)}. ` +
      `The interval is ${Math.round((last - first) * 1000)} ms.`;
  }

  function method() {
    return radio.find(item => item.checked).value;
  }

  function showMethod() {
    const key = method();
    const milliseconds = data.mean_rmse_ms[key].toFixed(key === 'repeat' ? 2 : 3);
    field('method-readout').value = descriptions[key] + ' Mean error ' + milliseconds + ' ms.';
  }

  function readLink() {
    const state = new URLSearchParams(location.hash.slice(1));
    const time = Number(state.get('time'));
    slider.value = state.has('time') && Number.isFinite(time) && time >= +slider.min && time <= +slider.max
      ? Math.round(time / data.step_seconds) * data.step_seconds : data.first_issue_seconds;
    const selected = state.get('method');
    const matching = radio.find(item => item.value === selected);
    (matching ?? radio.find(item => item.value === 'belt')).checked = true;
    showClock();
    showMethod();
  }

  let shareRevision = 0;
  function updateLink(writeHistory = true) {
    shareRevision++;
    field('copy-fallback').hidden = true;
    field('share-url').value = '';
    field('copy-status').textContent = '';
    const query = new URLSearchParams({time: slider.value, method: method()});
    if (writeHistory) history.replaceState(null, '', '#' + query);
    for (const edition of document.querySelectorAll('[data-edition-link]')) {
      const url = new URL(edition.getAttribute('href'), location.href);
      url.hash = '#' + query;
      edition.href = url.href;
    }
  }

  slider.addEventListener('input', () => { showClock(); updateLink(); });
  radio.forEach(item => item.addEventListener('change', () => { showMethod(); updateLink(); }));
  addEventListener('hashchange', () => {
    if (location.hash.includes('=')) readLink();
    updateLink(false);
  });
  field('copy').addEventListener('click', async () => {
    updateLink();
    const revision = shareRevision, requestedUrl = location.href;
    const current = () => revision === shareRevision && requestedUrl === location.href;
    if (!navigator.clipboard?.writeText) {
      manualCopy();
      return;
    }
    try {
      await navigator.clipboard.writeText(requestedUrl);
      if (!current()) return;
      field('copy-fallback').hidden = true;
      field('copy-status').textContent = 'Link copied.';
    } catch {
      if (current()) manualCopy();
    }
  });

  function manualCopy() {
    const input = field('share-url');
    field('copy-fallback').hidden = false;
    input.value = location.href;
    input.focus();
    input.select();
    field('copy-status').textContent = 'This browser needs you to copy the link.';
  }

  readLink();
  updateLink(false);
})();
