import { parseArgs } from 'node:util';
import { loadGame } from './game.mjs';
import engine from '../dist/path-engine.js';

const { solve, verifyRoute } = engine;

try {
  const { values, positionals: goals } = parseArgs({ allowPositionals: true, options: {
    budget: { type: 'string' }, 'full-core': { type: 'boolean' },
    list: { type: 'boolean' }, help: { type: 'boolean' },
  } });
  if (values.help) {
    console.log('node ascensions-site/ascension-path/cli.mjs [--budget POINTS] [--full-core] CLUSTER_ID ...\n' +
      'node ascensions-site/ascension-path/cli.mjs --list');
  } else {
    const game = loadGame();
    if (values.list) console.log(game.map(group => group.id).join('\n'));
    else {
      if (values.budget !== undefined && !/^\d+$/.test(values.budget)) throw new Error('--budget must be a nonnegative integer');
      const budget = values.budget === undefined ? undefined : Number(values.budget);
      if (budget !== undefined && !Number.isSafeInteger(budget)) throw new Error('--budget exceeds the integer range');
      const start = performance.now();
      const result = solve(game, goals, { budget, fullCore: values['full-core'] });
      const ms = performance.now() - start;
      if (result.peak !== null) verifyRoute(game, goals, result);
      console.log(JSON.stringify({ goals, budget, ...result, ms }, null, 2));
    }
  }
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
