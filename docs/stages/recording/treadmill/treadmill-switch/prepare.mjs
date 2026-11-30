import { prepareClip } from '../spatial-recording.mjs';

const IDS = ['recent-load', 'low-load', 'later-step'];
const RECURRENT_BENCHMARK = 'https://github.com/eliminatenoise/NeuroTranslation/tree/ff0ae3e6c353451702477132a6b4164640f5a393/benchmarks/delayed-floor-force/recurrent';
const xyz = value => Array.isArray(value) && value.length === 3 && value.every(Number.isFinite);
const numbers = (value, count) => Array.isArray(value) && value.length === count && value.every(Number.isFinite);

export async function prepareTreadmill(packet) {
  const {schema, pointRateHz, forceRateHz, firstFrameOffset, lastFrameOffset, markers, connections, samples, sources} = packet;
  const frameCount = lastFrameOffset - firstFrameOffset + 1;
  if (schema !== 1 || pointRateHz !== 150 || forceRateHz !== 300 ||
      firstFrameOffset !== -24 || lastFrameOffset !== 15 ||
      !Array.isArray(markers) || markers.length !== 22 ||
      markers.some(name => typeof name !== 'string' || !/^[LR]\.\w+(?:\.\w+)*$/.test(name)) ||
      new Set(markers).size !== markers.length ||
      !Array.isArray(connections) || connections.some(path =>
        !Array.isArray(path) || path.length < 2 || path.some(name => !markers.includes(name))) ||
      !Array.isArray(samples) || samples.length !== IDS.length ||
      samples.some((sample,index) => sample.id !== IDS[index])) {
    throw Error('Invalid treadmill recording packet.');
  }

  await import('./weights.js');
  await import('./runtime.js');
  const {predict} = globalThis.NeuroTranslateForce;
  await Promise.all([
    import('./recurrent-weights.js'),
    import('./recurrent-mixed-weights.js'),
    import('./recurrent.js'),
  ]);
  const recurrent = globalThis.NeuroTranslateRecurrentForce;
  const mixedRecurrent = recurrent.create(globalThis.NeuroTranslateMixedRecurrentForceWeights);
  const prepared = samples.map(sample => {
    if (typeof sample.label !== 'string' || !sample.label ||
        !/^WBDS\d{2}walkT05\.c3d$/.test(sample.sourceFile) ||
        !/^[\da-f]{64}$/.test(sample.sourceSha256) ||
        !Number.isInteger(sample.issueFrame) || sample.issueFrame < -firstFrameOffset ||
        ![0,1].includes(sample.plateIndex) ||
        !numbers(sample.forceHistoryN,8) || !numbers(sample.frameForcesN,frameCount) ||
        !Number.isFinite(sample.measuredNs) ||
        !Array.isArray(sample.frames) || sample.frames.length !== frameCount ||
        !Array.isArray(sample.plates) || sample.plates.length !== 2 ||
        sample.plates.some(plate => !Array.isArray(plate) || plate.length !== 4 ||
          plate.some(p => !xyz(p) || p[2] !== 0))) {
      throw Error('Invalid treadmill recording.');
    }
    const surfaces = sample.plates.map((points, index) => ({
      points,
      label: index === 0 ? 'A' : 'B',
      highlighted: index === sample.plateIndex,
    }));
    const model = prepareClip({markers, frames:sample.frames},connections,surfaces);
    const forecasts = [0,80].map(gap => {
      const force_N = gap ? [...sample.forceHistoryN.slice(0,4),null,null,null,null] : sample.forceHistoryN;
      const forecast = predict({force_N});
      const gaitrec = recurrent.predict({force_N});
      const mixed = mixedRecurrent.predict({force_N});
      if (gaitrec.method !== mixed.method || gaitrec.passes !== mixed.passes) {
        throw Error('The recurrent forecast routes differ.');
      }
      return {
        ...forecast,
        gapMs:gap,
        recurrentGaitrecNs:gaitrec.forecast_N_s,
        recurrentMixedNs:mixed.forecast_N_s,
        recurrentPasses:gaitrec.passes,
        recurrentMethod:gaitrec.method,
      };
    });
    return {
      ...sample,
      forceN:sample.frameForcesN,
      forecasts,
      model,
      selected:-1,
    };
  });
  const stepMs = 1000 / pointRateHz;
  return {
    startMs:firstFrameOffset*stepMs,
    stepMs,
    issueMs:0,
    sources:{...sources,study:'https://pubmed.ncbi.nlm.nih.gov/29707431/',forecast:sources?.model,
      recurrent:RECURRENT_BENCHMARK},
    samples:prepared,
  };
}
