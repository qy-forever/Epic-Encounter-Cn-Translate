import assert from 'node:assert/strict';
import test from 'node:test';
import { loadGame } from './game.mjs';
import engine from '../dist/path-engine.js';

const { solve, verifyRoute, moves } = engine;

const game = loadGame();

test('Crossroads gives one per base node and another one per type at completion', () => {
  const core = game.find(group => group.id === 'Crossroads');
  const full = core.states.find(state => state.complete);
  assert.deepEqual(full.reward, [2, 2, 2, 2, 2]);
  for (const [i, reward] of [[0, 0], [1, 4], [2, 2], [3, 3], [4, 1]]) {
    const node = `Node_${i}`;
    const single = core.states.find(state => state.points === 1 && state.nodes[0].choice === node);
    assert.deepEqual(single.reward, [0, 0, 0, 0, 0].map((_, type) => Number(type === reward)));
    const incomplete = core.states.find(state => state.points === 4 && state.nodes.every(item => item.choice !== node));
    assert.deepEqual(moves(core, full, incomplete).remove, [node]);
    assert.deepEqual(incomplete.reward, [1, 1, 1, 1, 1].map((value, type) => type === reward ? 0 : value));
    assert.equal(full.points - incomplete.points, 1);
  }
});

test('tail refunds remove Tier 1 and Tier 2 completion bonuses and retain earlier node rewards', () => {
  const hornet = game.find(group => group.id === 'Force_TheHornet');
  const hornetFull = hornet.states.find(state => state.complete);
  const hornetPartial = hornet.states.find(state => state.points === 2);
  assert.deepEqual(hornetFull.reward, [3, 0, 0, 0, 1]);
  assert.deepEqual(moves(hornet, hornetFull, hornetPartial).remove, ['Node_2.0']);
  assert.deepEqual(hornetPartial.reward, [0, 0, 0, 0, 0]);

  const arcanist = game.find(group => group.id === 'Force_TheArcanist');
  const entropy = points => arcanist.states.find(state => state.points === points && state.nodes[1]?.choice === 'Node_1.1');
  const full = entropy(5);
  const incomplete = entropy(4);
  assert.deepEqual(entropy(2).reward, [0, 1, 0, 0, 0]);
  assert.deepEqual(full.reward, [3, 1, 0, 0, 0]);
  assert.deepEqual(moves(arcanist, full, incomplete).remove, ['Node_4.0']);
  assert.equal(full.points - incomplete.points, 1);
  assert.deepEqual(incomplete.reward, [0, 1, 0, 0, 0]);

  const crossroads = game.find(group => group.id === 'Crossroads');
  const coreFull = crossroads.states.find(state => state.complete);
  let points = 0;
  const path = [[crossroads, coreFull], [hornet, hornetFull], [arcanist, full]].flatMap(([group, state]) =>
    state.nodes.map(node => ({ cluster: group.id, action: 'allocate', nodes: [node.choice], used: ++points })));
  const undoLast = { cluster: arcanist.id, action: 'refund', nodes: ['Node_4.0'] };
  verifyRoute(game, ['Crossroads'], { path: [...path, { ...undoLast, used: 12 }], peak: 13, sustain: 12 });
  const switched = { cluster: arcanist.id, action: 'switch', nodes: ['Node_1.0'], used: 13 };
  verifyRoute(game, [arcanist.id], { path: [...path, switched], peak: 13, sustain: 13 });
  const withoutHornet = [...path, { cluster: hornet.id, action: 'refund', nodes: hornetFull.nodes.map(node => node.choice), used: 10 }];
  verifyRoute(game, [arcanist.id], { path: withoutHornet, peak: 13, sustain: 10 });
  assert.throws(() => verifyRoute(game, ['Crossroads'], {
    path: [...withoutHornet, { ...undoLast, used: 9 }], peak: 13, sustain: 9,
  }), /Invalid state/);
});

test('reads the real Conqueror gate', () => {
  const conqueror = game.find(group => group.id === 'Force_TheConqueror');
  assert.equal(conqueror.cascadeRefunds, true);
  assert.equal(conqueror.nodes.length, 5);
  assert.deepEqual(conqueror.requirements, [7, 1, 0, 0, 5]);
});

test('proves Conqueror needs 15 points and can keep it for 15', () => {
  const goals = ['Force_TheConqueror'];
  assert.equal(solve(game, goals, { budget: 14 }).peak, null);
  const result = solve(game, goals, { budget: 15 });
  assert.deepEqual([result.peak, result.sustain], [15, 15]);
  verifyRoute(game, goals, result);
});

test('accounts for refunds, a partial Tier 2 and switching a paid choice', () => {
  const goals = ['Force_TheArcher', 'Force_TheTiger'];
  assert.equal(solve(game, goals, { budget: 11 }).peak, null);
  const result = solve(game, goals, { budget: 12 });
  assert.equal(result.peak, 12);
  assert(result.path.some(step => step.action === 'refund'));
  verifyRoute(game, goals, result);
  const step = result.path.findIndex(step => step.action === 'refund');
  const path = result.path.slice();
  path[step] = { ...path[step], used: path[step].used + 1 };
  assert.throws(() => verifyRoute(game, goals, { ...result, path }), /Invalid state/);
});

test('requires one refund at a time if the game corrects the subsequent-node count', () => {
  const fixedGame = game.map(group => ({ ...group, cascadeRefunds: false }));
  const goals = ['Force_TheArcher', 'Force_TheTiger'];
  const result = solve(fixedGame, goals, { budget: 12 });
  assert.equal(result.peak, 12);
  assert(result.path.some(step => step.action === 'refund'));
  assert(result.path.filter(step => step.action === 'refund').every(step => step.nodes.length === 1));
  verifyRoute(fixedGame, goals, result);
});

test('automatically finds the minimum above the old 26 point ceiling', () => {
  const goals = ['Force_TheConqueror', 'Force_TheKraken', 'Life_TheGoddess'];
  const result = solve(game, goals);
  assert(result.peak > 26);
  assert.equal(solve(game, goals, { budget: result.peak - 1 }).peak, null);
  verifyRoute(game, goals, result);
});
