'use strict';
const $=id=>document.getElementById(id);
const D=JSON.parse($('dataset').textContent),B=D.basins,R=D.reaches,P=R.filter(q=>q.coverage==='RC');
const pos='#007569',neg='#b84920',ink='#102f42',purple='#895595',blue='#267bb0',grey='#607888';
let sel=13,stage=0,tab=0,seg,sort='ID',dir=1,high=false;
const title=d=>d.system, sign=x=>x<0?neg:pos;
const f=(x,n=2,s=false)=>x==null?'—':(x<0?'−':s&&x>0?'+':'')+Math.abs(x).toFixed(n);
const val=(x,n=2,s=true)=>f(x,Math.abs(x)<.01&&x!==0?4:n,s);
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const opt=(s,c)=>'<span style="color:'+c+'">'+s+'</span>',leg=(s,c)=>'<span><i class="sw" style="background:'+c+'"></i>'+s+'</span>';
const btn=(s,k,idx,a)=>'<button data-'+k+'="'+idx+'" aria-pressed="'+(idx===a)+'">'+s+'</button>';
const range=n=>Array.from({length:n},(_,k)=>k),code=n=>String(n).padStart(2,'0');
const target=()=>B[sel-1], group=()=>R.filter(r=>r.ID===sel), unit=()=>stage?'%':' Gt';
const fields=['delta_Gt','CT_pct','IG_pct','Projection_pct'],field=()=>fields[stage];
const color=x=>stage===1?(x>=60?'#42367b':x>=25?'#684ba0':'#42658f'):sign(x);
const metric=x=>val(x,stage===1?1:2,stage!==1)+unit();
const modeNames=()=>['Amplitude change','Temporal cancellation','Spatial interference','GRACE projection'];
const desc=()=>['Across 13 rivers, adding channel storage increases annual mass amplitude in eight systems and reduces it in five.','Differences in reach timing reduce the net amplitude by 2.8% to 90.2% relative to the sum of reach amplitudes.','In all 13 systems, the magnitude of spatial interference is smaller than that of temporal interference at the modelled scale.','In the Angara, the surface water amplitude reaches 25.86% of TWS amplitude, but its signed projection is −25.38%.'][stage];
const metricNames=()=>['Combined minus reservoir amplitude','Inter-reach cancellation','Spatial interference index','Projection onto TWS'];
const poses=[[333,53],[115,162],[207,247],[489,300],[235,383],[468,201],[678,373],[485,25],[469,119],[777,22],[888,85],[909,150],[876,234]];
function drawMap(){
 const small=$('map').clientWidth<640,v=field(),n=B.filter(q=>q[v]>0).length;
 const labs=[['Increase','Decrease'],[],['Constructive','Destructive'],['Positive','Negative']][stage];
 $('maphead').innerHTML='<b>'+metricNames()[stage]+'</b><div class="legend">'+(stage===1?leg('<25%',color(10))+leg('25–60%',color(35))+leg('≥60%',color(70)):leg(labs[0]+' · '+n,pos)+leg(labs[1]+' · '+(13-n),neg))+'</div>';
 let lines='',labels='',shapes='';
 for(const d of B){
  let i=d.ID-1,[area,river,x,y]=D.geo[i],[u,w]=poses[i],c=color(d[v]),on=d.ID===sel;
  let name=esc(title(d)),value=metric(d[v]),wid=small?64:Math.max(93, name.length*8.45+18,value.length*9+15),h=small?60:44;
  shapes+='<path data-id="'+d.ID+'" style="cursor:pointer" d="'+area+'" fill="'+c+'" fill-opacity="'+(on?.55:.22)+'" stroke="'+c+'" stroke-width="'+(on?1.65:.85)+'"/><path d="'+river+'" fill="none" stroke="'+ink+'" stroke-width="'+(on?2:1.25)+'"/>';
  lines+='<path d="M'+x+' '+y+' L'+u+' '+w+'" stroke="'+c+'" stroke-width="'+(on?2:1.1)+'" opacity=".75"/>';
  labels+='<g tabindex="0" role="button" aria-label="'+name+' '+value+'" class="place" data-id="'+d.ID+'" style="color:'+c+'"><circle cx="'+x+'" cy="'+y+'" r="'+(on?6:4.5)+'" fill="currentColor" stroke="white" stroke-width="1.4"/><circle cx="'+x+'" cy="'+y+'" r="13" fill="transparent"/><g transform="translate('+u+' '+w+')"><rect class="flag" x="'+(-wid/2)+'" y="'+(-h/2)+'" width="'+wid+'" height="'+h+'" fill="'+(on?c:'white')+'" fill-opacity="'+(on?1:.91)+'" stroke="'+(on?c:'#dbe6e7')+'" stroke-width=".8" rx="'+(small?32:6)+'"/><g text-anchor="middle" style="color:'+(on?'white':c)+'">'+(small?'<text y="11" style="font-size:34px;font-weight:720">'+d.ID+'</text>':'<text class="name" y="-4" style="color:'+(on?'white':ink)+'">'+name+'</text><text class="value" y="14">'+value+'</text>')+'</g></g></g>';
 }
 $('map').innerHTML='<svg viewBox="0 -12 1000 459" aria-label="'+'Study basins'+'"><path fill="#e2e8e5" stroke="#fbfdfb" stroke-width=".85" d="'+D.land+'"/>'+shapes+lines+labels+'</svg>';
 $('mapfoot').innerHTML='<span>'+('Select a '+(small?'number':'basin')+' for details')+'</span><span>'+'Equal Earth · Study reaches and basin outlines'+'</span>';
}
function selected(){
 const q=target(),n=q[field()],c=color(n),max=Math.max(q.reservoirs_Gt,q.channels_Gt,q.combined_Gt);
 const line=(label,a,u,v,co,pr=2)=>'<div><div class="metric"><span>'+label+'</span><strong>'+f(a,pr)+' '+u+'</strong></div>'+(v?'<div class="track"><span style="background:'+co+';width:'+Math.abs(100*a/v)+'%"></span></div>':'')+'</div>';
 const m=(s,a,b)=>'<div class="metric">'+s+'<strong>'+a+' '+b+'</strong></div>';
 const items=[
  [line('Reservoirs',q.reservoirs_Gt,'Gt',max,purple,sel===4?3:2)+line('Channels',q.channels_Gt,'Gt',max,blue)+line('Combined',q.combined_Gt,'Gt',max,ink,sel===4?3:2),
   'Adding channels changes the annual amplitude by '+opt('<b>'+f(q.relative_change_pct,2,true)+'%</b>',c)+'. Each component retains its annual phase.'],
  [m('Sum of amplitudes',f(q.sum_Gt),'Gt')+m('Net amplitude',f(q.net_Gt),'Gt')+m('Matched mass',f(q.mean_Gt,3),'Gt')+m('Mean separation',f(q.distance_km,1),'km')+m('First moment',f(q.moment_Gt_km,1),'Gt·km'),'The first moment averages monthly matched mass times spatial separation. It describes redistribution, not measured transfers.'],
  [m('Temporal index',f(q.IT_pct,2,true),'%')+m('Spatial index',f(q.IG_pct,2,true),'%')+m('Within reaches',f(q.within_pct,2,true),'%')+m('Between reaches',f(q.between_pct,2,true),'%'),'Degree 60, 300 km Gaussian filtering, integrated over the sphere. Within- and between-reach indices have different denominators.'],
  [m('Basin TWS',f(q.G_Gt),'Gt')+m('Mascon surface water',f(q.RC_Gt),'Gt')+m('Amplitude ratio',f(q.Amplitude_ratio_pct),'%')+m('Phase difference',f(q.phase_TWS_deg,1),'°'),'Projection equals the amplitude ratio times the cosine of the phase difference. A negative sign denotes an opposing component.']
 ][stage];
 $('selected').innerHTML='<div class="selblock"><div class="selhead"><span class="overline">'+'River system'+' &nbsp; '+code(sel)+' / 13</span><div><button data-step="-1" aria-label="Previous">‹</button><button data-step="1" aria-label="Next">›</button></div></div><h2>'+title(q)+'</h2><div class="sub">'+''+q.available+' reaches'+' / '+q.paired+' pairs'+'</div><div class="big" style="color:'+c+'">'+metric(n).replace(unit(),'<small>'+unit()+'</small>')+'</div><div class="sub">'+modeNames()[stage]+'</div></div><div class="metrics">'+items[0]+'</div><div><p class="explain">'+items[1]+'</p><a class="action" href="#details">'+'Explore reaches'+'<span>↓</span></a></div>';
}
function overview(){
 $('subtitle').textContent=desc();
 $('tabs').innerHTML=modeNames().map((s,i)=>btn(s,'stage',i,stage)).join('');
 drawMap();selected();
}
function grid(){
 const cols=[['ID','River'],['reservoirs_Gt','Reservoirs'+' · Gt'],['channels_Gt','Channels'+' · Gt'],['combined_Gt','Combined'+' · Gt'],['delta_Gt','ΔA · Gt'],['CT_pct','Cancel.'+' %'],['mean_Gt','Matched'+' · Gt'],['moment_Gt_km','Moment'+' · Gt·km'],['IT_pct','Iₜ %'],['IG_pct','Iɢ %'],['Amplitude_ratio_pct','Ratio'+' %'],['Projection_pct','Proj.'+' %']];
 let a=[...B].sort((a,b)=>dir*(a[sort]-b[sort]));
 $('grid').innerHTML='<table><thead><tr>'+cols.map(([k,l])=>'<th><button data-sort="'+k+'" class="'+(k===sort?'active':'')+'">'+l+(k===sort?(dir<0?' ↓':' ↑'):' ↕')+'</button></th>').join('')+'</tr></thead><tbody>'+a.map(q=>'<tr class="'+(sel===q.ID?'on':'')+'" data-row="'+q.ID+'">'+cols.map(([k,l],i)=>{
 if(!i)return '<td><button data-row="'+q.ID+'"><span>'+code(q.ID)+'</span>'+title(q)+'</button></td>';
 const x=q[k],signed=[4,8,9,11].includes(i),co=signed?sign(x):ink,bar=k===field(),max=Math.max(...B.map(r=>Math.abs(r[k])));
 return '<td class="'+(bar?'bar':'')+'" style="color:'+co+'">'+val(x,i===6||i===1&&q.ID===4||i===3&&q.ID===4?3:[5,7].includes(i)?1:2,signed)+(bar?'<i style="right:12px;width:'+Math.abs(x/max)*72+'%;background:'+color(x)+'"></i>':'')+'</td>';
 }).join('')+'</tr>').join('')+'</tbody></table>';
}
function csvDownload(rows,file){
 const cols=Array.from(new Set(rows.flatMap(q=>Object.keys(q))));
 const text=[cols,...rows.map(q=>cols.map(k=>q[k]??''))].map(row=>row.map(x=>'"'+String(x).replaceAll('"','""')+'"').join(',')).join('\r\n');
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\ufeff'+text],{type:'text/csv;charset=utf-8'}));a.download=file+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000);
}
function leg3(){
 return '<div class="legend curveLegend">'+leg('Reservoir',purple)+leg('Channel',blue)+leg('Combined',ink)+'</div>';
}
function segmentName(q){
 const tr=s=>s==='Route start'?'Start':s==='Route end'?'End':s;
 return esc(tr(q.up))+' – '+esc(tr(q.down));
}
function pairs(){
 let list=group(),q=list.find(a=>a.seg===seg);
 if(!q)q=list.filter(d=>d.coverage==='RC'&&(!high||d.supported)).sort((a,b)=>Math.abs(b.interference_pct)-Math.abs(a.interference_pct))[0];
 if(!q){high=false;q=list.find(d=>d.coverage==='RC')}
 seg=q.seg;
 let show=high?P.filter(q=>q.supported):P;
 const nx=show.filter(q=>q.interference_pct>0).length;
 let cells='',dots='',axes='';
 const X=a=>55+525*a/180,Y=b=>283-b*257;
 for(let k=0;k<=6;k++)axes+='<text x="'+X(k*30)+'" y="304" text-anchor="middle">'+(k*30)+'°</text>';
 for(let k=0;k<=4;k++)axes+='<text x="44" y="'+(Y(k/4)+5)+'" text-anchor="end">'+f(k/4,2)+'</text>';
 for(let k=0;k<50;k++){
  let z=k/50;cells+='<rect x="55" y="'+Y(z+.02)+'" width="525" height="5.6" fill="url(#ramp)" opacity="'+(z+.02)+'"/>';
 }
 const ordered=[...show].sort((a,b)=>((a.ID===sel)+2*(a.seg===seg))-((b.ID===sel)+2*(b.seg===seg)));
 for(let a of ordered){
  let hit=a.seg===seg,here=a.ID===sel,co=here?sign(a.interference_pct):ink;
  dots+='<circle class="point" data-point="'+a.seg+'" cx="'+X(a.phase_deg)+'" cy="'+Y(a.K)+'" r="'+(hit?7.2:here?5.5:3.6)+'" fill="'+(a.supported?co:'white')+'" stroke="'+(hit?'#ffb521':a.supported?'white':co)+'" stroke-width="'+(hit?3:here?2:1.3)+'" opacity="'+(here?1:.63)+'"/>';
 }
 const svg='<svg viewBox="0 0 605 342" aria-label="Phase difference and amplitude matching"><defs><linearGradient id="ramp"><stop stop-color="#178d82"/><stop offset=".5" stop-color="#faf9f2"/><stop offset="1" stop-color="#e27a4a"/></linearGradient></defs>'+cells+'<path d="M55 26V283H580V26Z" fill="none" stroke="#adbec4"/><path d="M317.5 26V283M55 154.5H580" stroke="#6e8993" stroke-dasharray="4 4"/>'+axes+'<text x="318" y="332" text-anchor="middle">'+'Annual phase difference'+'</text><text transform="translate(13 154) rotate(-90)" text-anchor="middle">'+'Amplitude matching K'+'</text>'+dots+'</svg>';
 const status=q.coverage==='RC'?f(q.interference_pct,2,true)+'%':q.coverage==='R'?'Reservoir only':q.coverage==='C'?'Channel only':'No estimate';
 let metrics=q.coverage==='RC'?'Phase '+f(q.phase_deg,1)+'° &nbsp;·&nbsp; K '+f(q.K,3)+' &nbsp;·&nbsp; I '+opt(status,sign(q.interference_pct))+' &nbsp;·&nbsp; '+(q.supported?'Higher coverage':'Lower coverage'):status;
 let rows=list.map(a=>'<button data-seg="'+a.seg+'" class="'+(seg===a.seg?'on':'')+'" title="'+segmentName(a)+'"><b>'+code(a.reach)+'</b><span>'+segmentName(a)+'</span><strong style="color:'+(a.coverage==='RC'?sign(a.interference_pct):grey)+'">'+(a.coverage==='RC'?f(a.interference_pct,1,true)+'%':a.coverage==='R'?'R only':a.coverage==='C'?'C only':'—')+'</strong></button>').join('');
 return '<div class="panel"><div class="charthead"><h3>'+'Annual interference'+' · '+show.length+'</h3><label class="tag"><input type="checkbox" id="high" '+(high?'checked':'')+'> '+'Higher coverage on plot'+'</label></div><div class="legend">'+leg('Constructive'+' '+nx,pos)+leg('Destructive'+' '+(show.length-nx),neg)+'</div><div class="chart">'+svg+'</div><div class="tag">'+'Background shows I = K cos φ. Filled and open points indicate higher and lower coverage. Select a point to inspect a reach.'+'</div></div><div class="panel"><div class="charthead"><h3>'+title(target())+' · '+code(q.reach)+'</h3><button class="csv" data-file="reaches">'+'Reaches'+' ↓ CSV</button></div><b>'+segmentName(q)+'</b><p>'+metrics+'</p><div class="tag">'+'Reservoir / Channel / Available sum'+' (Mt)<br><b>'+[q.R_Gt,q.C_Gt,q.available_net_Gt].map(v=>v==null?'—':val(1000*v,2,false)).join(' &nbsp; / &nbsp; ')+'</b></div><div class="seglist" style="margin-top:12px">'+rows+'</div></div>';
}
const svgLine=(x1,y1,x2,y2,co,extra='')=>'<path d="M'+x1+' '+y1+'L'+x2+' '+y2+'" stroke="'+co+'" '+extra+'/>';
let chartData={};
function graph(id,arr,labels,xt,unit,colors=[purple,blue,ink],zero=true){
 const vals=arr.flatMap(r=>r.slice(1)).filter(v=>v!=null),max=Math.max(...vals),min=zero?Math.min(0,...vals):Math.min(...vals),w=562,h=215;
 const x=a=>60+w*a/arr.at(-1)[0],y=a=>236-h*(a-min)/(max-min||1);
 let axis='',curves='';
 for(let j=0;j<5;j++){
  let a=min+(max-min)*j/4;
  axis+=svgLine(60,y(a),622,y(a),Math.abs(a)<1.e-11?'#9bb1bc':'#dde7e9')+'<text text-anchor="end" x="52" y="'+(y(a)+5)+'">'+f(a,max-min>75?0:max-min>5?1:2)+'</text>';
 }
 if(min<0)axis+=svgLine(60,y(0),622,y(0),'#87a4ae');
 for(let [a,s] of xt)axis+='<text text-anchor="middle" x="'+x(a)+'" y="259">'+s+'</text>';
 labels.forEach((l,k)=>{
  let path='',pen='M';
  for(let r of arr){if(r[k+1]==null){pen='M';continue}path+=pen+x(r[0]).toFixed(2)+' '+y(r[k+1]).toFixed(2);pen='L'}
  curves+='<path d="'+path+'" stroke="'+colors[k]+'" stroke-linejoin="round" fill="none" stroke-width="'+(k===labels.length-1?3:2.3)+'" '+(id==='profile'&&k<2?'stroke-dasharray="5 3"':'')+'/>';
 });
 chartData[id]={arr,labels,unit};
 return '<div class="chart"><svg viewBox="0 0 656 271">'+axis+curves+'<path id="cross'+id+'" stroke="#678694" stroke-dasharray="4 3"/><rect data-chart="'+id+'" fill="transparent" x="60" y="15" width="562" height="225"/></svg></div>';
}
const label3=()=>['Reservoir','Channel','Combined'];
function toc(){
 return [5,6].map(r=>{
  let series=D.case.filter(v=>v.reach===r),q=P.find(v=>v.ID===3&&v.reach===r),color=sign(q.interference_pct);
  let arr=series.map((v,i)=>[i,v.R_Mt,v.C_Mt,v.combined_Mt]);
  return '<div class="panel"><div class="charthead"><h3>'+code(r)+' &nbsp; '+segmentName(q)+'</h3><b>'+opt('I = '+f(q.interference_pct,1,true)+'%',color)+'</b></div><div class="tag">'+'Monthly anomaly'+' · Mt &nbsp; / &nbsp; '+'Phase difference '+f(q.phase_deg,1)+'°</div>'+graph('toc'+r,arr,label3(),[[0,'2023'],[6,'Jul'],[12,'2024'],[18,'Jul'],[24,'2025'],[30,'Jul'],[35,'Dec']],'Mt')+leg3()+'<p>'+'Including the channel changes the annual amplitude from '+f(q.R_Gt*1000,2)+' Mt '+'to '+f(q.available_net_Gt*1000,2)+' Mt'+'. Monthly anomalies include reconstructed values. Timing alone does not establish operational intent.'+'</p><div class="flex"><button data-segcase="'+q.seg+'">'+'Locate on phase plot'+' ↗</button><button data-file="case'+r+'">'+'With ONS levels & flows'+' ↓ CSV</button></div></div>';
 }).join('');
}
function profile(){
 let q=target(),a=D.profiles[sel-1],end=a.at(-1)[0];
 let x=range(5).map(i=>[i*end/4,Math.round(i*end/4)]);
 let cyc=D.cycles.filter(v=>v.system===q.system);
 return '<div class="panel"><div class="charthead"><h3>'+'Annual gravity response along the route'+'</h3><span class="tag">10⁻³ Gt / 0.5° '+'cell'+'</span></div>'+graph('profile',a,label3(),x,'10⁻³ Gt')+'<div class="tag" style="text-align:center">'+'Downstream distance'+' (km)</div>'+leg3()+'<p>'+'Degree 60 and 300 km Gaussian filter. Gaps are outside the mask. The route may revisit a grid cell. Do not sum values along the profile.'+'</p></div><div class="panel"><div class="charthead"><h3>'+'Matched mass over the annual cycle'+'</h3><span class="tag">Gt</span></div>'+graph('cycle',cyc.map(v=>[v.month-1,v.matched_Gt]),['Matched mass'],[[0,'Jan'],[3,'Apr'],[6,'Jul'],[9,'Oct'],[11,'Dec']],'Gt',[blue])+'<p>'+'Mean matched mass '+f(q.mean_Gt,3)+' Gt · '+'Mean first moment '+f(q.moment_Gt_km,1)+' Gt·km'+'. Differences use the fitted annual cycle.'+'</p><div class="flex"><button data-file="cycle">'+'Cycle'+' ↓ CSV</button><button data-file="profile">'+'Profile data'+' ↓ CSV</button></div></div>';
}
function details(){
 $('detailTitle').textContent=tab===2?'Adjacent reaches · Tocantins':'Basin and reach details';
 $('basin').innerHTML=B.map(q=>'<option value="'+q.ID+'" '+(q.ID===sel?'selected':'')+'>'+code(q.ID)+'　'+title(q)+'</option>').join('');
 $('detailTabs').innerHTML=['Phase and amplitude','Profile and annual cycle','Tocantins case'].map((s,i)=>btn(s,'tab',i,tab)).join('');
 chartData={};$('view').innerHTML='<div class="detail">'+[pairs,profile,toc][tab]()+'</div>';
 let a=document.querySelector('.seglist .on');if(a && a.offsetTop-a.parentElement.offsetTop>a.parentElement.clientHeight-45)a.parentElement.scrollTop=a.offsetTop-a.parentElement.offsetTop-70;
}
function all(){
 
 $('methods').textContent='Methods';
 $('kicker').textContent='2023–2025　/　MULTISENSOR OBSERVATIONS';
 $('title').textContent='Seasonal water storage in regulated rivers';
 $('download').innerHTML='<svg width="17" height="17" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.75"><path d="M10 1V13M5 8l5 5 5-5M2 13v5h16v-5"/></svg>'+'Basin data'+' · CSV';
 $('tableTitle').textContent='Annual signals across all Basin data';$('reset').textContent='Order by ID';
 $('note').textContent='Select column headings to sort and rivers to return to the map. ΔA is the change after adding channels. Iₜ and Iɢ are temporal and spatial interference. Amplitude ratio and signed projection use native JPL mascons.';
 overview();details();grid();
}
function choose(i,s){
 sel=i;seg=s;if(tab===2)tab=0;
 drawMap();selected();details();grid();
}
function action(el){
 const d=el.dataset;
 if(d.stage!==undefined){stage=+d.stage;overview();grid()}
 if(d.id)choose(+d.id);
 if(d.step)choose((sel-1+Number(d.step)+13)%13+1);
 if(d.tab!==undefined){tab=+d.tab;if(tab===2){sel=3;seg=undefined;drawMap();selected();grid()}details()}
 if(d.row){choose(+d.row);$('tabs').scrollIntoView({block:'start'})}
 if(d.sort){dir=sort===d.sort?-dir:d.sort==='ID'?1:-1;sort=d.sort;grid()}
 if(d.point!==undefined||d.segcase!==undefined){let ix=Number(d.point??d.segcase);tab=0;if(!R[ix].supported)high=false;choose(R[ix].ID,ix)}
 if(d.seg!==undefined){seg=+d.seg;if(!R[seg].supported)high=false;details()}
 if(d.file==='reaches')csvDownload(R,'river-reaches');
 if(d.file==='cycle')csvDownload(D.cycles.filter(v=>v.system===target().system),'cycle-'+code(sel));
 if(d.file==='profile')csvDownload(D.profiles[sel-1].map(([km,r,c,a])=>({km,R_Mt:r,C_Mt:c,combined_Mt:a})),'profile-'+code(sel));
 if(d.file?.startsWith('case'))csvDownload(D.case.filter(q=>q.reach===+d.file.slice(-1)),d.file+'-Tocantins');
}
document.addEventListener('click',e=>{
 hideTip();const el=e.target.closest('[data-id],[data-stage],[data-step],[data-row],[data-sort],[data-tab],[data-point],[data-seg],[data-segcase],[data-file]');
 if(el)action(el);
});
document.addEventListener('keydown',e=>{if(['Enter',' '].includes(e.key)&&e.target.matches('.place')){e.preventDefault();action(e.target);document.querySelector('.place[data-id="'+sel+'"]').focus()}});

$('download').onclick=()=>csvDownload(B,'river-mass-2023-2025');
$('reset').onclick=()=>{sort='ID';dir=1;grid()};
$('basin').onchange=e=>choose(+e.target.value);
$('view').onchange=e=>{if(e.target.id==='high'){high=e.target.checked;if(high){const s=group().find(a=>a.supported);if(s)seg=s.seg}details()}};
$('methods').onclick=()=>{
 const lines=[
 ['Coverage','The mapped main stems include 109 reservoirs and 102 channel objects. Of 125 reaches, 87 have both estimates, 22 only reservoirs, 15 only channels and one has neither. Missing components remain unestimated.'],
 ['Annual amplitude','Fit a trend, intercept, annual and semiannual harmonics to reconstructed monthly anomalies. Add complex annual coefficients before taking their magnitude. ΔA = |R + C| − |R|. The amplitude is half the peak-to-trough range of the annual term.'],
 ['Interference','I = K cos φ, with K = 2|R||C| / (|R|² + |C|²). Negative interference can still leave the combined amplitude above the reservoir-only value. Higher coverage requires both objects to have 12 or more direct months across at least eight calendar months, two observations in each year and design condition number ≤15.'],
 ['Redistribution','Time cancellation = 1 − |Σ Zⱼ| / Σ |Zⱼ|. Matched mass is the smaller of total gains and losses between consecutive months. The first moment averages mass times the separation of their centroids.'],
 ['Gravity and TWS','The spatial index uses degree 60 and 300 km smoothing. JPL RL06.3 v04 CRI terrestrial water storage (TWS) is a separate comparison. With mascon-weighted surface water S and basin TWS G, amplitude ratio = |S/G| and signed projection = Re(S/G). Neither estimates explained variance.']];
 $('abouttext').innerHTML='<h2>'+'Methods and data'+'</h2>'+lines.map(([h,d])=>'<h3>'+h+'</h3><p>'+d+'</p>').join('')+'<p style="margin-top:18px"><a href="https://github.com/strongwen/reservoir-channel-interference" target="_blank" rel="noopener">'+'Code and credits'+' ↗</a></p>';$('about').showModal();
};
let cross;
function hideTip(){if(cross)cross.removeAttribute('d');$('tip').hidden=true}
function hover(e){
 const item=e.target.closest('[data-point],[data-chart],[data-id]');
 if(!item){hideTip();return}
 const d=item.dataset;let s='';
 if(d.point!==undefined){
  const q=R[+d.point];s='<b>'+title(B[q.ID-1])+' · '+code(q.reach)+'</b><br>'+segmentName(q)+'<br>φ '+f(q.phase_deg,1)+'° · K '+f(q.K,3)+' · I '+f(q.interference_pct,1,true)+'%';
 }else if(d.id){
  let q=B[+d.id-1];s='<b>'+title(q)+'</b><br>'+metricNames()[stage]+' &nbsp; '+metric(q[field()]);
 }else{
  let k=d.chart,{arr,labels,unit}=chartData[k],rect=item.getBoundingClientRect(),a=(e.clientX-rect.left)/rect.width*arr.at(-1)[0];
  let near=arr.reduce((x,z)=>Math.abs(z[0]-a)<Math.abs(x[0]-a)?z:x),v=near[0],px=60+562*v/arr.at(-1)[0];
  cross=$('cross'+k);cross.setAttribute('d','M'+px+' 15V240');
  s='<b>'+(k==='profile'?f(v,1)+' km':k==='cycle'?('Month '+(v+1)):(2023+Math.floor(v/12))+'-'+code(1+v%12))+'</b>';
  labels.forEach((l,i)=>{s+='<br>'+l+' &nbsp; '+f(near[i+1],3)+' '+unit});
 }
 const box=$('tip');box.innerHTML=s;box.hidden=false;box.style.left=Math.max(5,Math.min(innerWidth-box.offsetWidth-7,e.clientX+13))+'px';box.style.top=Math.max(5,e.clientY+box.offsetHeight+20<innerHeight?e.clientY+14:e.clientY-box.offsetHeight-14)+'px';
}
document.addEventListener('pointermove',hover);document.addEventListener('pointerdown',hover);window.addEventListener('scroll',hideTip,{passive:true});document.documentElement.addEventListener('pointerleave',hideTip);
let small=$('map').clientWidth<640;window.addEventListener('resize',()=>{let a=$('map').clientWidth<640;if(a!==small){small=a;drawMap()}});
all();
