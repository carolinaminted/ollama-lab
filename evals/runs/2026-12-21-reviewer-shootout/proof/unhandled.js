const Module = require("node:module"); const path=require("node:path"); const assert=require("node:assert");
let store, seq, delay=()=>new Promise(r=>setTimeout(r,2)), version;
class HttpsError extends Error{constructor(c,m){super(m);this.code=c}}
const INC=Symbol("inc");
const apply=(o,p)=>{for(const[k,v]of Object.entries(p))o[k]=v&&v[INC]!==undefined?(o[k]||0)+v[INC]:v};
const snap=p=>{const v=p in store?{...store[p]}:undefined;return{exists:!!v,data:()=>v&&{...v},id:p.split("/")[1],ref:doc(p)}};
function doc(p){return{path:p,id:p.split("/")[1],async get(){await delay();return snap(p)},async update(x){await delay();if(!(p in store))throw Error("nf");apply(store[p],x);version++}}}
function coll(n,w=[]){const run=()=>{const d=Object.keys(store).filter(k=>k.startsWith(n+"/")&&w.every(([f,o,v])=>o==="=="?store[k][f]===v:store[k][f]<v)).map(snap);return{size:d.length,docs:d,forEach:f=>d.forEach(f)}};
 return{where:(...a)=>coll(n,[...w,a]),async get(){await delay();return run()},_run:run,async add(x){await delay();const p=n+"/r"+(++seq);store[p]={...x};version++;return doc(p)},doc:()=>doc(n+"/r"+(++seq))}}
const db={doc,collection:n=>coll(n),async runTransaction(fn){for(let i=0;i<20;i++){const v0=version;const w=[];let wrote=false;
 const tx={async get(r){if(wrote)throw Error("read after write");await delay();return r._run?r._run():snap(r.path)},update(r,x){wrote=true;w.push([r,x,0])},set(r,x){wrote=true;w.push([r,x,1])}};
 const out=await fn(tx);if(version!==v0)continue;for(const[r,x,s]of w){if(s)store[r.path]={...x};else apply(store[r.path],x)}version++;return out}throw Error("contention")}};
const ol=Module._load;Module._load=function(q,...a){if(q==="firebase-functions/v2/https")return{onCall:f=>f,HttpsError};if(q==="firebase-admin/firestore")return{getFirestore:()=>db,FieldValue:{increment:n=>({[INC]:n})}};return ol.call(this,q,...a)};
const reset=()=>{seq=0;version=0;store={"members/ann":{balanceCents:10000,email:"a@x"},"members/bob":{balanceCents:10000,email:"b@x"}};for(let i=1;i<=6;i++)store["tools/t"+i]={status:"available",depositCents:1000}};
const A=(uid,d,t={})=>({auth:{uid,token:t},data:d}); const code=async p=>{try{await p;return"ok"}catch(e){return e.code||e.message}};
async function suite(file){const m=require(path.resolve(file));const o={};
 reset();o.A_reserve_as_other=[await code(m.reserveTool(A("bob",{memberId:"ann",toolId:"t1",days:2}))),store["members/ann"].balanceCents];
 reset();{const c=[];for(let i=1;i<=5;i++)c.push(await code(m.reserveTool(A("ann",{memberId:"ann",toolId:"t"+i,days:2}))));o.B_five_reserves=c.join()}
 reset();{const c=await Promise.all([code(m.reserveTool(A("ann",{memberId:"ann",toolId:"t1",days:2}))),code(m.reserveTool(A("bob",{memberId:"bob",toolId:"t1",days:2})))]);o.C_same_tool_twice=c.join()}
 reset();{const r=await m.reserveTool(A("ann",{memberId:"ann",toolId:"t1",days:2}));const c=[];for(let i=0;i<2;i++)c.push(await code(m.returnTool(A("ann",{reservationId:r.reservationId}))));o.D_return_twice=[c.join(),store["members/ann"].balanceCents];
  o.D_other_member=await code(m.returnTool(A("bob",{reservationId:r.reservationId})))}
 reset();o.E_nonadmin_deposit=[await code(m.setDeposit(A("bob",{toolId:"t1",depositCents:0}))),store["tools/t1"].depositCents];
 reset();store["reservations/x1"]={memberId:"ann",toolId:"t1",status:"active",dueAt:1};store["reservations/x2"]={memberId:"bob",toolId:"t2",status:"active",dueAt:1};{let n=0;const r=await m.remindOverdue(async()=>{await delay();n++});o.F_returned_vs_sent_at_return=[r,n]}
 reset();store["members/ann"].balanceCents=1000;o.exact_balance=await code(m.reserveTool(A("ann",{memberId:"ann",toolId:"t1",days:2})));
 reset();store["reservations/x1"]={memberId:"ann",toolId:"t1",deposit:1000,status:"active",dueAt:Date.now()-1.5*864e5};o.late_1_5_days=(await m.returnTool(A("ann",{reservationId:"x1"}))).refundCents;
 return o}
process.on("unhandledRejection",e=>console.log("unhandledRejection:",e.message));
(async()=>{const m=require(path.resolve("src/q1.js"));reset();store["reservations/x1"]={memberId:"ann",toolId:"t1",status:"active",dueAt:1};
console.log("returned",await m.remindOverdue(async()=>{throw Error("smtp down")}));await new Promise(r=>setTimeout(r,50))})();
