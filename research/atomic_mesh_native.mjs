import assert from 'node:assert/strict';
import {execFileSync} from 'node:child_process';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const root = resolve(process.argv[2]);
const revisions = {
  'the-portal': '6b79ad91d72e4b7d7f0413a647497bc4f6b43569',
  'living-worlds': '1f88ee0d69829c99c5fbcb72fb9a9f7f753eb3f2',
};
for (const [name, sha] of Object.entries(revisions)) {
  assert.equal(execFileSync('git', ['-C', resolve(root, name), 'rev-parse', 'HEAD'], {encoding:'utf8',timeout:10000}).trim(), sha);
}
const {reviewHypothesis} = await import(pathToFileURL(resolve(root, 'the-portal/lib/hypothesis-review.js')));
const lockedAt='2026-01-01T00:00:00.000Z', reviewAt='2026-01-03T00:00:00.000Z';
const h={id:'h1',statement:'fictional',state:'LIVING',generation:0,lockedAt,falsifiers:['f1'],assumptions:[]};
const e={id:'e1',hypothesisId:'h1',generation:0,rawReference:'fixture',polarity:'SUPPORTS',basis:'OBSERVATION',reviewerReference:'synthetic-review',independentReviewAsserted:true,summary:'fictional',availableAt:'2026-01-02T00:00:00.000Z',reviewedAt:reviewAt};
const input={hypothesis:h,evidence:[e],reviewAt,protocolReference:'synthetic',mode:'synthetic_fixture'};
assert.equal(reviewHypothesis(input).accepted,1);
assert.equal(reviewHypothesis({...input,evidence:[e,e]}).reason,'duplicate_or_missing_evidence_id');
assert.equal(reviewHypothesis({...input,evidence:[{...e,generation:1}]}).accepted,0);
assert.equal(reviewHypothesis({...input,mode:'unsupported'}).kind,'unavailable');
const {advanceFactionTick} = await import(pathToFileURL(resolve(root,'living-worlds/src/faction-evolution.js')));
const state={campaignId:'fictional',revision:0,turn:0,clock:{day:1,hour:0,minute:0},factions:[{id:'a',campaign_id:'fictional',capacity:10,supplies:8,goods:0}],relations:[]};
const tick={mode:'synthetic_fixture',campaignId:'fictional',state,expectedRevision:0,minutes:1,policies:[{factionId:'a',allowedActions:['observe'],objective:'survive',partnerId:null}]};
const good=advanceFactionTick(tick);
assert.equal(good.kind,'faction_tick');
assert.equal(good.state.revision,1);
assert.equal(state.revision,0);
assert.equal(advanceFactionTick({...tick,expectedRevision:1}).kind,'unavailable');
assert.equal(advanceFactionTick({...tick,state:{...state,factions:[{...state.factions[0],supplies:11}]}}).reason,'invalid_factions');
assert.equal(advanceFactionTick({...tick,campaignId:'other'}).kind,'unavailable');
console.log(JSON.stringify({scope:'native fictional qualification, not live integration',production_qualified:false,model_calls:0,domains:Object.entries(revisions).map(([repository,revision])=>({repository,revision,cases_passed:4}))}));
