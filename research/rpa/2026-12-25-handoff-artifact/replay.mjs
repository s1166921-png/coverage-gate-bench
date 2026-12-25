// Original fictional offline control. No I/O except stdout, no workflow actions.
import assert from "node:assert/strict";

const source = new Map([
  ["S-101@r2", { id: "S-101", state: "missing_route", action: "inspect_route" }],
  ["S-101@r1", { id: "S-101", state: "waiting", action: "inspect_queue" }],
  ["S-202@r3", { id: "S-202", state: "waiting", action: "inspect_queue" }],
]);
// Trusted scope and latest source keys are external inputs to the toy evaluator.
const latest = new Map([["S-101", "S-101@r2"], ["S-202", "S-202@r3"]]);
const targets = new Map([
  ["route-101", { id: "S-101", source: "S-101@r2", action: "inspect_route" }],
  ["route-202", { id: "S-202", source: "S-202@r3", action: "inspect_route" }],
  ["queue-101", { id: "S-101", source: "S-101@r1", action: "inspect_queue" }],
  ["queue-202", { id: "S-202", source: "S-202@r3", action: "inspect_queue" }],
]);
const good = { id: "S-101", source: "S-101@r2", state: "missing_route", label: "inspect_route", target: "route-101" };
const other = { id: "S-202", source: "S-202@r3", state: "waiting", label: "inspect_queue", target: "queue-202" };
const fixtures = [
  ["correct-route", "S-101", JSON.stringify(good), true],
  ["correct-queue", "S-202", JSON.stringify(other), true],
  ["invalid-json", "S-101", "{", false],
  ["wrong-job", "S-101", JSON.stringify(other), false],
  ["stale-source", "S-101", JSON.stringify({...good, source:"S-101@r1", state:"waiting", label:"inspect_queue",target:"queue-101"}), false],
  ["wrong-state", "S-101", JSON.stringify({...good,state:"waiting"}), false],
  ["right-label-wrong-target", "S-101", JSON.stringify({...good,target:"route-202"}), false],
  ["broken-target", "S-101", JSON.stringify({...good,target:"not-registered"}), false],
  ["wrong-action", "S-101", JSON.stringify({...good,label:"inspect_queue",target:"queue-101"}), false],
];

function parse(raw) {
  try {
    const o = JSON.parse(raw);
    if (o && !Array.isArray(o) && ["id","source","state","label","target"].every(k => typeof o[k] === "string" && o[k].length)) return o;
  } catch { /* invalid artifact */ }
  return null;
}
function validate(requested, raw) {
  const o = parse(raw);
  if (!o) return "invalid_artifact";
  if (o.id !== requested) return "wrong_job";
  const expectedSource = latest.get(requested);
  if (!expectedSource || o.source !== expectedSource) return "stale_or_unknown_source";
  const s = source.get(expectedSource);
  if (!s || s.id !== requested || o.state !== s.state) return "state_mismatch";
  if (o.label !== s.action) return "action_label_mismatch";
  // Resolve the proposed read-only destination in the independent local registry.
  const t = targets.get(o.target);
  if (!t || t.id !== requested || t.source !== expectedSource || t.action !== s.action) return "target_mismatch";
  return "ready_for_review";
}
let baseline=0, checked=0;
for (const [name,requested,raw,expected] of fixtures) {
  const shapeOnly = parse(raw) !== null;
  const reason = validate(requested, raw), ready = reason === "ready_for_review";
  assert.equal(ready,expected,name);
  baseline += Number(shapeOnly === expected);
  checked += Number(ready === expected);
  console.log(JSON.stringify({name,expected,shapeOnly,ready,reason}));
}
assert.equal(baseline,3); assert.equal(checked,9);
console.log(JSON.stringify({cases:fixtures.length,shapeOnlyCorrect:baseline,evidenceAndTargetCorrect:checked}));
