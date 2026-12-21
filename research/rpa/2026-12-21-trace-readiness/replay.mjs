// Original fictional manifests; checks declared trace references only.
const expected=['run1','cfg1',4];
const artifacts=(log=expected,snapshot=expected,input=expected)=>[log,snapshot,input];
const fixtures=[
 ['success with matching evidence',true,artifacts(),true],
 ['failed with matching evidence',false,artifacts(),true],
 ['pruned after success',true,artifacts(null,null,null),false],
 ['log prefix only',true,artifacts(expected,null,null),false],
 ['snapshot only',true,artifacts(null,expected,null),false],
 ['snapshot points at checkpoint 3',true,artifacts(expected,['run1','cfg1',3]),false],
 ['log prefix points at another run',true,artifacts(['run2','cfg1',4]),false],
 ['input points at changed config',true,artifacts(expected,expected,['run1','cfg2',4]),false]
];
const results={};
for(const [name,rule] of Object.entries({
 succeeded:(s,a)=>s,
 present:(s,a)=>a.every(Boolean),
 matching:(s,a)=>a.every(ref=>Array.isArray(ref)&&ref.length===expected.length&&ref.every((v,i)=>v===expected[i]))
})) results[name]=fixtures.filter(([,s,a,want])=>rule(s,a)===want).length;
if(results.matching!==fixtures.length) throw new Error('trace readiness regression');
console.log(JSON.stringify({cases:fixtures.length,results},null,2));
