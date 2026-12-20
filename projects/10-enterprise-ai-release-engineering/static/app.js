const el=id=>document.getElementById(id)
const table=(head,rows)=>'<div class="scroll" tabindex="0"><table><tr>'+head.split('|').map(h=>'<th>'+h+'</th>').join('')+'</tr>'+rows.map(row=>'<tr>'+row.map(v=>'<td class="'+(v==='BLOCK'||v==='PASS'?v:'')+'">'+v+'</td>').join('')+'</tr>').join('')+'</table></div>'
let epoch=0
async function show(){
 const token=++epoch,key=el('choice').value[0],view=el('view')
 view.textContent='Loading evidence…'
 try{
 const res=await fetch('/case/'+key)
 if(!res.ok)throw Error()
 const r=await res.json()
 if(token!==epoch)return
 const s=r.groups.overall,m=r.metrics
 const delta=([a,b])=>Math.round(100*(b-a)/a)+'%'
 const expected={A:'Block finance losses despite aggregate gains',B:'Block excess cost and latency',C:'Approve offline then roll back at 25%',D:'Promote through all stages',E:'Withhold approval for small samples',F:'Block malformed extraction and unsupported citations'}
 view.innerHTML=`<section><small>BASELINE 111 → ${key} / ${r.manifest.profile}</small><strong class="${r.verdict}">${r.verdict}</strong>
 <p>Expected · ${expected[key]}<br>Aggregate policy · ${r.aggregate} &nbsp; / &nbsp; Local evaluation · ${r.processing.toFixed(2)} ms</p>
 <div class="cards">${Object.entries({'Quality':(100*(s.candidate-s.baseline)/s.n).toFixed(1)+' pp','Cost':delta(m.cost),'Latency':delta(m.latency),'Finance losses':r.groups.finance.losses}).map(([k,v])=>'<div>'+k+'<strong>'+v+'</strong></div>').join('')}</div></section>
 <section><h2>Paired outcomes</h2>${table('Segment|N|Base ✓|New ✓|Pass rate|95% interval|Lost|Gained',Object.entries(r.groups).map(([k,g])=>[k,g.n,g.baseline,g.candidate,'<progress value="'+g.candidate+'" max="'+g.n+'"></progress> '+(100*g.candidate/g.n).toFixed(1)+'%',g.interval.join(' – '),g.losses,g.gains]))}
 <p>Cost per pass · ${m['cost per pass'].map(x=>x.toFixed(2)).join(' → ')} units</p></section>
 <details open><summary>Release gates</summary>${table('Gate|Observed|Required relation|Threshold|Result',r.gates)}</details>
 <section><h2>Traffic replay</h2><div id="trace"></div><button id="next">Advance stage</button></section>
 <details><summary>Case evidence</summary>${table('ID|Task|Base|New|Valid|Supported|Safe',r.pairs)}</details>
 <details><summary>Manifest</summary><pre>${JSON.stringify(r.manifest,null,2)}</pre></details>`
 let step=0
 const next=el('next')
 next.disabled=!r.timeline.length
 if(next.disabled)next.textContent='Approval required'
 next.onclick=()=>{
 const t=r.timeline[step++]
 el('trace').innerHTML+='<p>'+t.state+' · '+(t.reason?t.reason+' → '+t.active:t.target+'% target · '+t.visible+'/1000 visible · '+(100*t.quality).toFixed(1)+'% pass · '+t.ms+' ms · '+t.extra_cost+' extra units')+'</p>'
 next.disabled=step===r.timeline.length
 }
 }catch{if(token===epoch)view.textContent='Evidence unavailable. Select another experiment.'}
}
el('choice').onchange=show
show()
fetch('/benchmark').then(r=>r.text()).then(t=>el('bench').textContent=t).catch(()=>el('bench').textContent='Benchmark unavailable')
