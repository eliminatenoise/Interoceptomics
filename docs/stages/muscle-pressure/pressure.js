import {mountForearm} from './forearm.mjs';
    const data = JSON.parse(document.getElementById('recording').textContent);
    const phases = document.querySelectorAll('#phases button');
    const slider = document.getElementById('frame');
    const fibre = document.getElementById('fibre');
    const canvas = document.getElementById('chart');
    const ctx = canvas.getContext('2d');
    const force = data.trace.force_newtons;
    const firing = data.trace.normalized_firing;
    const state = { bin: 475, phase: null, fibre: 0 };
    const forearm = mountForearm(document.getElementById('forearm-model'), () => {
      setEditionLink();
      rememberBin();
    });
    const dash = value => value.toFixed(3).replace(/^-/, '−');
    const side = 32;
    const endPadding = 12;

    function drawDots(container, values) {
      const points = values.map((value, index) => {
        const point = document.createElement('i');
        point.className = 'dot';
        point.dataset.fibre = String(index + 1);
        point.title = 'Fibre ' + (index + 1);
        point.style.left = (100 * (value + 2) / 3.5) + '%';
        point.style.top = (.12 + (index % 5) * .39) + 'rem';
        return point;
      });
      container.replaceChildren(...points);
    }

    function showPhase(phase) {
      if (state.phase === phase) return;
      state.phase = phase;
      phases.forEach(button => button.setAttribute('aria-pressed', Number(button.dataset.phase) === phase));
      const baseline = phase === 0;
      document.querySelectorAll('#phase-stats .axis, #phase-stats .dots').forEach(plot => plot.hidden = baseline);
      for (const condition of ['fixed', 'moving']) {
        const label = document.getElementById(condition + '-values');
        if (baseline) {
          label.textContent = 'Reference from before the first press.';
          continue;
        }
        const summary = data[condition][phase - 1];
        label.textContent =
          'Mean change ' + dash(summary.mean) + '. ' + summary.below + ' of 14 below baseline.';
        drawDots(document.getElementById(condition + '-dots'), summary.values);
      }
    }

    function drawChart() {
      if (!ctx) return;
      const width = canvas.clientWidth;
      const height = canvas.clientHeight;
      const visible = width - side - endPadding;
      if (visible < 1) return;
      const density = Math.min(devicePixelRatio || 1, 2);
      canvas.width = Math.round(width * density);
      canvas.height = Math.round(height * density);
      ctx.setTransform(density, 0, 0, density, 0, 0);
      const x = bin => side + visible * bin / (force.length - 1);
      const block = Math.floor(state.bin / 100);
      ctx.fillStyle = '#eee5f4';
      ctx.fillRect(x(block * 100), 24, x(Math.min(599, (block + 1) * 100)) - x(block * 100), 188);
      ctx.font = '12px system-ui, sans-serif';
      const plot = (values, top, color, title, low, high) => {
        const bottom = top + 65;
        const v = value => bottom - 65 * (value - low) / (high - low);
        ctx.fillStyle = color;
        ctx.fillText(title, side, top - 9);
        ctx.lineWidth = 1;
        ctx.strokeStyle = '#cfc4ba';
        for (const tick of new Set([low, 0, high])) {
          ctx.beginPath(); ctx.moveTo(side, v(tick)); ctx.lineTo(x(599), v(tick)); ctx.stroke();
          ctx.fillStyle = '#57515a'; ctx.fillText(String(tick), 4, v(tick) + 4);
        }
        ctx.lineWidth = 1.65;
        ctx.strokeStyle = color;
        ctx.beginPath();
        values.forEach((value, bin) => {
          if (bin === 0) ctx.moveTo(x(bin), v(value));
          else ctx.lineTo(x(bin), v(value));
        });
        ctx.stroke();
        ctx.fillStyle = color;
        ctx.beginPath(); ctx.arc(x(state.bin), v(values[state.bin]), 4, 0, 2 * Math.PI); ctx.fill();
      };
      plot(force, 28, '#a04516', 'Probe force (N)', 0, 3);
      plot(firing, 134, '#582b80', 'Scaled firing', Math.floor(Math.min(...firing)), Math.ceil(Math.max(...firing)));
      ctx.strokeStyle = '#201b27';
      ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(x(state.bin), 24); ctx.lineTo(x(state.bin), 212); ctx.stroke();
      ctx.fillStyle = '#57515a';
      ctx.fillText('0 s', side, 230); ctx.fillText('30 s', x(300) - 12, 230);
      ctx.fillText('60 s', x(599) - 24, 230);
    }

    function showBin(bin, updateLink = true) {
      state.bin = Math.min(599, Math.max(0, bin));
      const phase = Math.floor(state.bin / 100);
      slider.value = String(state.bin);
      const time = (state.bin * data.step_seconds).toFixed(1) + ' s';
      const position = time + ' · ' + data.phases[phase];
      slider.setAttribute('aria-valuetext', position);
      document.getElementById('time').value = position;
      document.getElementById('force').value = force[state.bin].toFixed(3) + ' N';
      document.getElementById('firing').value = dash(firing[state.bin]);
      showPhase(phase);
      showFibre();
      forearm.setReading(state.bin, force[state.bin]);
      setEditionLink();
      drawChart();
      if (updateLink) rememberBin();
    }

    function rememberBin() {
      try {
        history.replaceState(null, '', currentHash());
      } catch (error) {
        if (error.name !== 'SecurityError') throw error;
      }
    }

    function currentHash() {
      return '#bin=' + state.bin + (state.fibre ? '&fibre=' + state.fibre : '') +
        (forearm.site === 'fingers' ? '' : '&site=' + forearm.site);
    }

    function setEditionLink() {
      document.getElementById('edition').hash = currentHash();
      document.body.dataset.forearmPressureView = currentHash().slice(1);
      document.body.dataset.ready = '1';
    }

    function showFibre() {
      fibre.value = String(state.fibre);
      for (const point of document.querySelectorAll('.dot[data-fibre]')) {
        point.classList.toggle('fibre-selected', Number(point.dataset.fibre) === state.fibre);
      }
      const output = document.getElementById('fibre-value');
      const epoch = state.phase - 1;
      output.hidden = state.fibre === 0 || epoch < 0;
      if (output.hidden) return;
      const index = state.fibre - 1;
      const still = data.fixed[epoch].values[index];
      const moving = data.moving[epoch].values[index];
      const reading = 'Fibre ' + state.fibre + ' · Still hand ' + dash(still) + ' · Moving hand ' + dash(moving);
      if (output.value !== reading) output.value = reading;
    }

    function chooseFibre(number) {
      state.fibre = number;
      showFibre();
      setEditionLink();
      rememberBin();
    }

    function readLink() {
      const settings = new URLSearchParams(location.hash.slice(1));
      const bin = settings.get('bin');
      const selected = settings.get('fibre');
      forearm.select(settings.get('site'));
      state.fibre = /^([1-9]|1[0-4])$/.test(selected ?? '') ? Number(selected) : 0;
      showBin(/^\d{1,3}$/.test(bin ?? '') && Number(bin) < 600 ? Number(bin) : 475, false);
    }

    fibre.addEventListener('change', () => chooseFibre(Number(fibre.value)));
    document.getElementById('phase-stats').addEventListener('click', event => {
      const dot = event.target.closest('.dot[data-fibre]');
      if (dot) chooseFibre(Number(dot.dataset.fibre));
    });

    phases.forEach(button => button.addEventListener('click', () => showBin(100 * Number(button.dataset.phase) + 50)));
    slider.addEventListener('input', () => showBin(slider.valueAsNumber, false));
    slider.addEventListener('change', rememberBin);
    canvas.addEventListener('click', event => {
      const width = canvas.clientWidth - side - endPadding;
      if (width > 0) showBin(Math.round((event.offsetX - side) * 599 / width));
    });
    window.addEventListener('hashchange', readLink);
    new ResizeObserver(drawChart).observe(canvas);
    readLink();
