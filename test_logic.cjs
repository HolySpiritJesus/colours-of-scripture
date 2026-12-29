// GPL-3.0-or-later. Run: node test_logic.cjs
// A minimal DOM shim exercises application logic; it is NOT a browser/device test.
const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const html=fs.readFileSync(__dirname+'/dist/index.html','utf8');
const code=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const storage=new Map();let confirm=true;
function boot(){
 let elements=new Map();
 function element(id){if(!elements.has(id))elements.set(id,{id,innerHTML:'',textContent:'',style:{},classList:{add(){},remove(){},toggle(){}},addEventListener(){},querySelector(){return {scrollIntoView(){}}},scrollLeft:0,scrollTop:0,clientWidth:500,clientHeight:600,showModal(){},close(){}});return elements.get(id)}
 let ctx=vm.createContext({document:{getElementById:element},window:{scrollTo(){},addEventListener(){}},localStorage:{getItem:k=>storage.get(k)||null,setItem:(k,v)=>storage.set(k,v)},confirm:()=>confirm,alert:()=>{},console,JSON,Set,Number,Error,Math});
 vm.runInContext(code,ctx);return {ctx,run:s=>vm.runInContext(s,ctx),element}
}
const priorProgress={creation:[0,1],noah:[0]};
let {run,element}=boot();
const originalIds=JSON.parse(run('JSON.stringify(pages.slice(0,6).map(p=>p.id))'));
const oldState=Object.fromEntries(originalIds.map(id=>[id,[0,1]]));
storage.set('colours-of-scripture-v1',JSON.stringify(oldState));
const upgrade=boot();
assert.equal(upgrade.run('key'),'colours-of-scripture-v1');
assert.equal(upgrade.run('pages.slice(0,6).every(p=>filled(p).length===2)'),true);
assert.equal(upgrade.run('filled(pages[6]).length'),0);
assert.equal(upgrade.run('filled(pages[7]).length'),0);
storage.set('colours-of-scripture-v1', JSON.stringify({...oldState,'heart-wreath':[0,1,2]}));
assert.equal(boot().run('filled(pages[6]).length'),3);
assert.equal(boot().run('filled(pages[7]).length'),0);
storage.clear();({run,element}=boot());
run("openPage('heart-wreath')");
assert.match(element('related-verses').innerHTML,/Psalm 27:1/);
assert.match(element('related-verses').innerHTML,/2 Timothy 1:7/);
assert.match(run("svg(current,'export')"),/I have nothing to fear/);
assert.equal(run('current.regions.length'),135);
run("openPage('creation')");
assert.equal(element('related-verses').innerHTML,'');
console.log('PASS old six-page progress preserved in v0.3.0, additional Scripture and devotional export');
run("openPage('mary-prayer')");
assert.match(element('related-verses').innerHTML,/John 2:5/);
assert.match(element('related-verses').innerHTML,/Philippians 4:6/);
assert.match(run("svg(current,'play')"),/pointer-events="none"/);
assert.equal(run("current.regions.length"),172);
assert.equal(run('pages.length'),8);
assert.equal(run('pages.reduce((a,p)=>a+p.regions.length,0)'),441);
assert.equal(run('pages.every(p=>new Set(p.regions.map(r=>r.id)).size===p.regions.length && p.regions.every(r=>r.c>=0&&r.c<p.palette.length&&r.x>=0&&r.x<480&&r.y>=0&&r.y<560))'),true);
console.log('PASS 8 pages, 441 unique valid regions and palette indices');
run("openPage('creation'); selected=1; paint(0)");assert.equal(run('filled(current).length'),0);
run('selected=current.regions[0].c; paint(current.regions[0].id)');assert.equal(run('filled(current).length'),1);
run('paint(current.regions[0].id)');assert.equal(run('filled(current).length'),1);
assert.equal(run('JSON.parse(localStorage.getItem(key)).creation.length'),1);
element('undo').onclick();assert.equal(run('filled(current).length'),0);
console.log('PASS correct colour, rejects wrong/duplicate colour, saves and undo');
element('hint').onclick();assert.equal(run('hinted!==null'),true);
element('plus').onclick();assert.equal(run('zoom'),1.5);
element('minus').onclick();assert.equal(run('zoom'),1);
console.log('PASS hint and zoom state');
run('for(const p of pages){openPage(p.id); for(const r of p.regions){selected=r.c;paint(r.id)} if(pct(p)!==100)throw Error(p.id)}');
assert.equal(run('pages.every(p=>pct(p)===100)'),true);
let reboot=boot();assert.equal(reboot.run('pages.every(p=>pct(p)===100)'),true);
console.log('PASS completion of every page and simulated local storage reload');
assert.equal(run("JSON.stringify(clean({creation:[0,0,999,-1,'2'],bogus:[1]}))"),'{"creation":[0]}');
assert.throws(()=>run('clean([])'));
assert.throws(()=>run('clean(null)'));
element('reset').onclick();assert.equal(run('filled(current).length'),0);
assert.equal(run("svg(current,'export').includes('data-region')"),false);
console.log('PASS import sanitisation, reset and non-interactive SVG export');
assert(!/<(?:script|link|img|iframe)[^>]+(?:src|href)\s*=\s*["']https?:/i.test(html));
assert(!/\b(?:fetch\s*\(|XMLHttpRequest|WebSocket|sendBeacon)\b/.test(code));
assert(html.includes("connect-src 'none'"));
console.log('PASS static external-resource and network API checks; CSP blocks connections');
