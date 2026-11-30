'use strict';

const gapControls = document.getElementById('gap-controls');
const choices = Array.from(gapControls.querySelectorAll('input'));
const defaultChoice = choices.find(choice => choice.defaultChecked);
const comparison = document.getElementById('gap-comparison');
const scores = comparison.querySelectorAll('.score');
const bars = comparison.querySelectorAll('.bar');
const status = document.getElementById('gap-status');
const maxError = 60;

function showGap(gap) {
  const row = document.getElementById('gap-' + gap);
  for (const [index, score] of scores.entries()) {
    const value = row.cells[index + 1].textContent;
    score.textContent = value;
    bars[index].style.width = Number(value) / maxError * 100 + '%';
  }
  if (gap === 'primary') {
    status.textContent = 'Average of 20, 40, 60, 100 and 120 ms gaps.';
  } else {
    const remaining = 8 - Number(gap) / 20;
    status.textContent = remaining + ' of 8 earlier force averages available.';
  }
}

function readGap() {
  const requested = new URL(location.href).searchParams.get('gap');
  const choice = choices.find(option => option.value === requested) ?? defaultChoice;
  choice.checked = true;
  showGap(choice.value);
}

gapControls.addEventListener('change', event => {
  const gap = event.target.value;
  showGap(gap);
  const url = new URL(location.href);
  url.searchParams.set('gap', gap);
  history.replaceState(history.state, '', url);
});
window.addEventListener('popstate', readGap);
readGap();
comparison.hidden = false;
