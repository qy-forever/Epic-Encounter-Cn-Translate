import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

import engine from '../dist/path-engine.js';

const { types, zeros, compile } = engine;

const core = 'Epic_Encounters_Core_63bb9b65-2964-4c10-be5b-55a63ec02fa0';
const goalsFolder = fileURLToPath(new URL(`../../unpacked/${core}/Mods/${core}/Story/RawFiles/Goals/`, import.meta.url));
const prefix = 'PROC_AMER_UI_Ascension_';
const chain = 'PROC_AMER_UI_ElementChain_Node_';
const definitions = ['AMER_GLO_UI_Ascension.txt', 'AMER_GLO_UI_Ascension_NodeRewards_Definitions.txt'];

function entries(folder) {
  const commands = new Set([
    ...['Define', 'AddNode', 'AddNode_Child', 'AddRequirement', 'AddReward'].map(name => `${prefix}NodeCluster_${name}`),
    `${prefix}Node_AddReward`, `${prefix}Node_AddReward_FromReal`, `${chain}RequiredLinks_Set`, `${chain}Link_Add`,
  ]);
  const result = [];
  for (const file of definitions) {
    const source = readFileSync(join(folder, file), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '');
    for (const line of source.split(/\r?\n/)) {
      const match = /^\s*(\w+)\((".*)\);/.exec(line);
      if (match && commands.has(match[1])) {
        const args = [...match[2].matchAll(/"([^"]*)"|(-?\d+(?:\.\d+)?)/g)]
          .map(([, str, number]) => str ?? Number(number));
        result.push([match[1], args]);
      } else if (match && match[2].startsWith('"AMER_UI_Ascension"') &&
                 /Link_Remove|ExclusionGroup/.test(match[1])) {
        throw new Error(`Unsupported ascension graph rule: ${line.trim()}`);
      }
    }
  }
  return result;
}

export function loadGame(folder = goalsFolder) {
  const elementChain = readFileSync(join(folder, 'AMER_GLO_UI__Shared__ElementChain.txt'), 'utf8');
  const subsequent = /QRY QRY_AMER_UI_ElementChain_CountSubsequentLinkedNodesOfState\([^\n]+\)[\s\S]+?(?=QRY QRY_AMER_UI_ElementChain_CountStoredNodesOfState)/.exec(elementChain)?.[0];
  const counter = /IntegerSum\(_Count, 1, _Output\)\s+THEN\s+NOT DB_AMER_UI_ElementChain_(Preceeding|Subsequent)LinkedNodesOfState_OUTPUT\(_Count\);/.exec(subsequent ?? '');
  if (!counter) throw new Error('Unsupported subsequent-node count in the game scripts');
  // In the bundled EE Core, the counter clears the preceding count and leaves zero among its results.
  const cascadeRefunds = counter[1] === 'Preceeding';
  const clusters = new Map();
  for (const [command, args] of entries(folder)) {
    if (command === `${prefix}NodeCluster_Define`) {
      const [, id] = args;
      clusters.set(id, { id, nodes: [], linked: [], linksRequired: new Map(), cascadeRefunds,
        requirements: zeros(), completion: zeros(), rewards: new Map() });
      continue;
    }
    const hasPath = /_AddNode(?:_Child)?$/.test(command) || command.startsWith(chain);
    const [id, ...argsForCluster] = hasPath ? args.slice(1) : args;
    if (command.startsWith(chain) && args[0] !== 'AMER_UI_Ascension') continue;
    const cluster = clusters.get(id);
    if (!cluster) throw new Error(`Unknown cluster in ${command}: ${id}`);
    const [node, value] = argsForCluster;
    if (command.endsWith('_AddNode')) {
      if (args.length !== 5) throw new Error(`Unsupported node definition in ${id}`);
      cluster.nodes.push({ id: `Node_${cluster.nodes.length}`, choices: [] });
    } else if (command.endsWith('_AddNode_Child')) {
      const parent = cluster.nodes.find(item => item.id === node);
      parent.choices.push(`${node}.${parent.choices.length}`);
    } else if (command.endsWith('RequiredLinks_Set')) {
      cluster.linksRequired.set(node, value);
    } else if (command.endsWith('Link_Add')) {
      cluster.linked.push([node, value]);
    } else if (command.includes('NodeCluster_')) {
      setReward(cluster[command.endsWith('AddRequirement') ? 'requirements' : 'completion'], node, value);
    } else {
      if (!cluster.rewards.has(node)) cluster.rewards.set(node, zeros());
      setReward(cluster.rewards.get(node), value, argsForCluster[2]);
    }
  }
  for (const group of clusters.values()) compile(group);
  if (!clusters.has('Crossroads')) throw new Error('Crossroads cluster is missing');
  return [...clusters.values()];
}

function setReward(vector, type, amount) {
  if (!types.includes(type) || !Number.isInteger(amount) || amount < 0) {
    throw new Error(`Unsupported embodiment value: ${type} ${amount}`);
  }
  vector[types.indexOf(type)] = amount;
}
