'use strict';
const R=18,C=30,$=id=>document.getElementById(id),names={astar:'A* search',dijkstra:'Dijkstra',bfs:'Breadth-first search'};
const descriptions={astar:'Uses Manhattan distance to guide the search. Finds a minimum-cost path on this grid.',dijkstra:'Expands the lowest known cumulative cost first. Finds a minimum-cost path.',bfs:'Explores in layers. Finds the fewest steps, but may choose costly terrain.'};
let grid,start,goal,mode='wall',cells=[],results=null,version=0,animation=0,running=false,shown=null;
function rng(seed){let x=seed>>>0;return ()=>{x=(Math.imul(1664525,x)+1013904223)>>>0;return x/4294967296;};}
function cancel(){version++;animation++;running=false;results=null;shown=null;$('run').disabled=false;$('export').disabled=true;$('results').innerHTML='<tr><td colspan="5">Run a comparison to see results.</td></tr>';$('status').textContent='Ready to explore.';}
function terrain(random){cancel();const next=rng(Number($('seed').value)||0);grid=Array.from({length:R},()=>Array.from({length:C},()=>random?(next()<.21?0:($('weighted').checked&&next()<.18?5:1)):1));start=9*C+2;goal=9*C+27;grid[9][2]=grid[9][27]=1;paint();}
function paint(visited=new Set(),path=new Set()){for(let i=0;i<cells.length;i++){const v=grid[Math.floor(i/C)][i%C],b=cells[i];let cls=i===start?'start':i===goal?'goal':v===0?'wall':path.has(i)?'path':visited.has(i)?'visited':v>1?'weight':'';b.className='cell '+cls;b.textContent=i===start?'S':i===goal?'G':v>1&&cls==='weight'?v:'';b.setAttribute('aria-label',`Row ${Math.floor(i/C)+1}, column ${i%C+1}, ${i===start?'start':i===goal?'goal':v===0?'wall':'cost '+v}`);}}
function edit(i){if(mode==='start'||mode==='goal'){if(i===(mode==='start'?goal:start))return;grid[Math.floor(i/C)][i%C]=1;if(mode==='start')start=i;else goal=i;}else{if(i===start||i===goal)return;grid[Math.floor(i/C)][i%C]=mode==='wall'?0:mode==='weight'?5:1;}cancel();paint();}
let focusIndex=0;
function focusCell(i, move=true){
  if(i<0||i>=R*C)return;
  cells[focusIndex].tabIndex=-1;
  focusIndex=i;
  cells[i].tabIndex=0;
  if(move)cells[i].focus();
}
for(let i=0;i<R*C;i++){
  const b=document.createElement('button');b.type='button';b.tabIndex=i===0?0:-1;
  b.addEventListener('focus',()=>focusCell(i,false));
  b.addEventListener('click',()=>edit(i));
  b.addEventListener('pointerenter',e=>{if(e.buttons===1&&['wall','weight','erase'].includes(mode))edit(i);});
  b.addEventListener('keydown',e=>{
    const row=Math.floor(i/C),col=i%C;
    const next={ArrowUp:row>0?i-C:i,ArrowDown:row<R-1?i+C:i,ArrowLeft:col>0?i-1:i,ArrowRight:col<C-1?i+1:i,Home:row*C,End:row*C+C-1}[e.key];
    if(next!==undefined){e.preventDefault();focusCell(next);}
  });
  cells.push(b);$('grid').append(b);
}
for(const b of document.querySelectorAll('[data-mode]'))b.addEventListener('click',()=>{mode=b.dataset.mode;document.querySelectorAll('[data-mode]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));});
function table(){const body=$('results');body.replaceChildren();for(const key of ['bfs','dijkstra','astar']){const r=results[key],tr=document.createElement('tr');if(key===$('algorithm').value)tr.className='selected-row';for(const v of [names[key],r.cost??'No route',r.path.length?r.path.length-1:'—',r.visited.length,r.runtime_ms.toFixed(3)]){const td=document.createElement('td');td.textContent=v;tr.append(td);}body.append(tr);}$('export').disabled=false;}
function finish(r){animation++;paint(new Set(r.visited),new Set(r.path));$('status').textContent=r.path.length?`${names[$('algorithm').value]} found a route costing ${r.cost}.`:'No route exists on this grid.';}
function animate(){if(!results)return;const r=results[$('algorithm').value];shown=r;const token=++animation;const visited=new Set();let i=0;function frame(){if(token!==animation)return;const end=Math.min(r.visited.length,i+Number($('speed').value));while(i<end)visited.add(r.visited[i++]);paint(visited);if(i<r.visited.length)requestAnimationFrame(frame);else finish(r);}requestAnimationFrame(frame);}
$('algorithm').addEventListener('change',()=>{$('description').textContent=descriptions[$('algorithm').value];if(results){table();animate();}});$('description').textContent=descriptions.astar;
$('random').addEventListener('click',()=>{ $('seed').value=(Number($('seed').value)+1)%1000000000;terrain(true);});$('clear').addEventListener('click',()=>terrain(false));$('seed').addEventListener('change',()=>terrain(true));$('weighted').addEventListener('change',()=>terrain(true));
$('run').addEventListener('click',async()=>{if(running)return;cancel();const token=version;running=true;$('run').disabled=true;$('status').textContent='Computing routes…';try{const response=await fetch('/api/search',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({grid,start,goal})});const data=await response.json();if(token!==version)return;if(!response.ok)throw Error(data.error);results=data;table();animate();}catch(e){if(token===version)$('status').textContent='Search failed: '+e.message;}finally{if(token===version){running=false;$('run').disabled=false;}}});
$('skip').addEventListener('click',()=>{if(shown)finish(shown);});$('export').addEventListener('click',()=>{if(!results)return;const rows=['algorithm,path_cost,steps,expanded,runtime_ms'];for(const [key,r] of Object.entries(results))rows.push([key,r.cost??'',r.path.length?r.path.length-1:'',r.visited.length,r.runtime_ms.toFixed(6)].join(','));const url=URL.createObjectURL(new Blob([rows.join('\n')+'\n'],{type:'text/csv'}));const a=document.createElement('a');a.href=url;a.download='routelab-comparison.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});terrain(true);
