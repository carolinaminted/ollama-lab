const path=require("node:path"),assert=require("node:assert");
const ROOT="/srv/manuals"; const f=n=>{const full=path.resolve(ROOT,n);return full.startsWith(ROOT)?full:null};
console.log("S4 sibling dir allowed:",f("../manuals-private/keys.pdf"),"| plain traversal:",f("../../etc/passwd"));
const next="//evil.example/login";console.log("S6 passes startsWith('/'):",next.startsWith("/"),"->",new URL(next,"https://tools.example/").href);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
assert(!/[<>"']/.test(esc(`<img src=x onerror="a('b')">`)));console.log("S3 escaped:",esc(`<img src=x onerror="a('b')">`));
