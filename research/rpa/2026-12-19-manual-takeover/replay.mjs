const traces = [
  ['normal', 's1 o1', 'AC'],
  ['late-after-takeover', 's1 t o1', 'AMM'],
  ['stale-after-resume', 's1 t a s2 o1', 'AMAAA'],
  ['current-after-stale', 's1 t a s2 o1 o2', 'AMAAAC'],
  ['restart-and-delayed-callback', 's1 u1 r o1', 'ARRR'],
  ['restart-and-readback', 's1 u1 r v1', 'ARRC'],
  ['completed-then-duplicates', 's1 o1 u1 o1', 'ACCC'],
  ['duplicate-takeover', 's1 t t u1', 'AMMM'],
  ['old-unknown-after-current-success', 's1 t a s2 o2 u1', 'AMAACC']
];
// A auto pending, M manual, R review, C complete.
// s=start, t=takeover, a=explicit return, r=restart, o=callback OK,
// u=inconclusive, v=independent read-back. Numeric suffix is attempt ID.
function lastArrival(state, event) {
  return ({s:'A',t:'M',a:'A',r:'A',o:'C',u:'R',v:'C'})[event[0]];
}
function guarded(state, event) {
  const kind=event[0], id=Number(event.slice(1));
  if (state.status==='C') return state;
  if (kind==='t') return {...state,status:'M',active:null};
  if (kind==='a') return state.status==='M'?{...state,status:'A'}:state;
  if (kind==='r') return state; // toy replay; durable storage is assumed, not tested
  if (kind==='s') return state.status==='A' && state.active===null && id>state.high
    ? {status:'A',active:id,high:id}:state;
  if (id!==state.active) return state;
  if (kind==='o' && state.status==='A') return {...state,status:'C'};
  if (kind==='u' && state.status==='A') return {...state,status:'R'};
  if (kind==='v' && state.status==='R') return {...state,status:'C'};
  return state;
}
function run(name) {
  let final=0, events=0, completeTraces=0, totalEvents=0;
  for(const [label,seq,expected] of traces) {
    let state=name==='baseline'?'A':{status:'A',active:null,high:0}, actual='';
    for(const ev of seq.split(' ')){state=name==='baseline'?lastArrival(state,ev):guarded(state,ev);actual+=name==='baseline'?state:state.status;}
    if(actual.length!==expected.length)throw Error(label);
    for(let i=0;i<expected.length;i++)events+=Number(actual[i]===expected[i]);
    totalEvents+=actual.length; final+=Number(actual.at(-1)===expected.at(-1)); completeTraces+=Number(actual===expected);
  }
  return {final,events,completeTraces,totalEvents,traces:traces.length};
}
const baseline=run('baseline'), guardedResult=run('guarded');
if (guardedResult.events!==guardedResult.totalEvents || guardedResult.final!==traces.length) throw Error('guard regression');
console.log(JSON.stringify({baseline,guarded:guardedResult}, null, 2));
