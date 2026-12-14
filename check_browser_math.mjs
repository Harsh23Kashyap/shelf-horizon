import fs from 'node:fs';
import zlib from 'node:zlib';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
import path from 'node:path';
import {number,distribution,metrics} from './site/math.mjs';
const root=path.dirname(fileURLToPath(import.meta.url));
const manifest=JSON.parse(fs.readFileSync(path.join(root,'results/manifest.json')));
let checked=0,maxError=0;
for(const entry of manifest){
 const world=JSON.parse(zlib.gunzipSync(fs.readFileSync(path.join(root,'results',entry.file))));
 for(const mode of ['agnostic','aware'])for(const saved of world.calendars[mode]){
  const actual=distribution(world,saved.calendar,mode),expected=saved.distribution.map(([x,p])=>[x,number(p)]);
  assert.deepEqual(actual.map(([x])=>x),expected.map(([x])=>x));
  for(let i=0;i<actual.length;i++){const error=Math.abs(actual[i][1]-expected[i][1]);assert(error<1e-12);maxError=Math.max(maxError,error);}
  const values=metrics(actual);assert(Math.abs(values.mean-number(saved.mean))<1e-12);assert(Math.abs(values.tail20-number(saved.tail20))<1e-12);checked++;
 }
}
assert.equal(checked,172032);console.log(JSON.stringify({state:'passed',complete_browser_distributions:checked,max_probability_error:maxError,tolerance:1e-12}));
