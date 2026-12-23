// Fictional read-only monitoring inputs. No external service or write.
const thresholdMinutes = 60; // illustrative, not a business SLA
const shiftFactor = { min: 1, s: 60, h: 1/60 };
const inputs = [
  { id: "zero", minutes: 0, shiftedUnit: "s", expected: "normal" },
  { id: "one", minutes: 1, shiftedUnit: "s", expected: "normal" },
  { id: "half-hour", minutes: 30, shiftedUnit: "s", expected: "normal" },
  { id: "below", minutes: 59, shiftedUnit: "s", expected: "normal" },
  { id: "threshold", minutes: 60, shiftedUnit: "h", expected: "overdue" },
  { id: "above", minutes: 90, shiftedUnit: "h", expected: "overdue" }
];
const state = m => m >= thresholdMinutes ? "overdue" : "normal";
const old = x => state(x.value); // assumes source unit is always minutes
function typed(x) {
  if (!Number.isFinite(x.value) || x.value < 0 ||
      !Object.hasOwn(shiftFactor, x.unit) || x.unit !== x.schemaUnit) return "unknown";
  return state(x.value / shiftFactor[x.unit]);
}
const groups = {
  baseline: inputs.map(({id,minutes,expected}) => ({id,value:minutes,unit:"min",schemaUnit:"min",expected})),
  shifted: inputs.map(({id,minutes,shiftedUnit,expected}) => ({
    id,value:minutes*shiftFactor[shiftedUnit],unit:shiftedUnit,schemaUnit:shiftedUnit,expected
  })),
  unresolved: [
   {id:"no-unit",value:90,unit:null,schemaUnit:null,expected:"unknown"},
   {id:"unknown-unit",value:90,unit:"ticks",schemaUnit:"ticks",expected:"unknown"},
   {id:"conflict",value:90,unit:"s",schemaUnit:"min",expected:"unknown"},
   {id:"negative",value:-1,unit:"min",schemaUnit:"min",expected:"unknown"}
  ]
};
let summary = {};
for (const [name,rows] of Object.entries(groups)) {
  const results = rows.map(x => ({id:x.id,expected:x.expected,old:old(x),typed:typed(x)}));
  const counts = [results.filter(x=>x.old===x.expected).length,
                  results.filter(x=>x.typed===x.expected).length];
  if (counts[1]!==rows.length) throw Error(name+" regression");
  summary[name] = {cases:rows.length,old:counts[0],typed:counts[1],results};
}
console.log(JSON.stringify(summary,null,2));
