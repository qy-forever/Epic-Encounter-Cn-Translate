import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { cpus } from 'node:os';
import { resolve, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import { runInNewContext } from 'node:vm';
import { loadGame } from './game.mjs';
import engine from '../dist/path-engine.js';

const { solve, verifyRoute } = engine;

const cases = [
  [['Force_TheConqueror'], ['conqueror']],
  [['Force_TheConqueror', 'Force_TheArcanist'], ['conqueror', 'arcanist']],
  [['Force_TheArcher', 'Force_TheTiger'], ['archer', 'tiger']],
  [['Form_TheBasilisk', 'Form_TheKey', 'Form_TheSilkworm'], ['basilisk', 'key', 'silkworm']],
  [['Entropy_TheImp', 'Entropy_BloodApe', 'Entropy_Extinction'], ['imp', 'blood_ape', 'extinction']],
];

function loadOriginal(folder, lodashPath) {
  const require = createRequire(join(folder, 'package.json'));
  const lodash = require(lodashPath ? resolve(lodashPath) : 'lodash');
  const app = readFileSync(join(folder, 'src/App.js'), 'utf8');
  const data = readFileSync(join(folder, 'src/Data.js'), 'utf8').replace('export const aspects', 'const aspects');
  const code = [
    data,
    app.slice(app.indexOf('// calculate embodiments rewarded'), app.indexOf('// Checkbox element')),
    app.slice(app.indexOf('class App extends'), app.indexOf('  renderResults()')) + '}',
    app.slice(app.indexOf('function getTotalPoints'), app.indexOf('export default App')),
    '({ App, aspects })',
  ].join('\n');
  return seed => {
    let state = seed;
    const math = Object.create(Math);
    math.random = () => {
      state = (Math.imul(1664525, state) + 1013904223) >>> 0;
      return state / 2 ** 32;
    };
    const runtime = runInNewContext(code, {
      Math: math, _: lodash.runInContext({ Math: math }), console: { log() {} },
      React: { Component: class { setState(patch) { Object.assign(this.state, patch); } } },
      window: { localStorage: { getItem: () => null } },
    });
    return { ...runtime, lodash: lodash.VERSION };
  };
}

const { values } = parseArgs({ options: {
  original: { type: 'string' }, lodash: { type: 'string' }, runs: { type: 'string', default: '5' },
} });
const runs = Number(values.runs);
if (!Number.isSafeInteger(runs) || runs < 1) throw new Error('--runs must be a positive integer');
const original = loadOriginal(values.original ? resolve(values.original) : fileURLToPath(new URL('../../ee2calc/', import.meta.url)), values.lodash);
const game = loadGame();
const median = samples => {
  const sorted = samples.slice().sort((a, b) => a - b);
  const i = Math.floor(sorted.length / 2);
  return Math.round(sorted.length % 2 ? sorted[i] : (sorted[i - 1] + sorted[i]) / 2);
};
console.log(JSON.stringify({ node: process.version, cpu: cpus()[0].model, lodash: original(1).lodash,
  runs, seeds: Array.from({ length: runs }, (_, i) => i + 1), originalIterations: 4000, exactBudget: 'auto' }));
for (const [goals, ids] of cases) {
  const baseline = [];
  const exact = [];
  let solution;
  let visited;
  for (let seed = 1; seed <= runs; seed++) {
    const { App, aspects } = original(seed);
    const app = new App();
    app.state.selection = ids.map(id => aspects[id]);
    let start = performance.now();
    await app.calculateShortestPath();
    const originalMs = performance.now() - start;
    const first = app.state.result?.bestBuilds[0];
    baseline.push({ ms: originalMs, points: first ? [first.maxPoints, first.points] : null });

    start = performance.now();
    const result = solve(game, goals);
    exact.push(performance.now() - start);
    verifyRoute(game, goals, result);
    solution = [result.peak, result.sustain];
    visited = result.visited;
  }
  console.log(JSON.stringify({ goals, original: baseline.map(run => run.points), originalMedianMs: median(baseline.map(run => run.ms)),
    exact: solution, exactMedianMs: median(exact), visited }));
}
