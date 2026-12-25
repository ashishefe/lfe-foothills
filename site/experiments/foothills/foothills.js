// Draws the seven headlines, their charts and the shared date slider. The figures are in the page, in #data.
{
const D=JSON.parse(document.getElementById('data').textContent),S=D.S;
const EP='https://epoch.ai/',WB='https://data.worldbank.org/indicator/',FR='https://fred.stlouisfed.org/series/';
// k, title, unit, number format, source name, link, period type, options
const C=(k,t,u,f,s,l,p,o={})=>({k,t,u,f,s,l,p,...o});
const n=(d,a='',b='')=>v=>a+v.toLocaleString('en-GB',{minimumFractionDigits:d,maximumFractionDigits:d})+b;
const hrs=v=>v>=10?n(0,'',' h')(v):v>=1?n(1,'',' h')(v):v*60>=1?n(0,'',' min')(v*60):'under 1 min';
const G=[
{id:'ability',nm:'What AI can do',claim:()=>`The best AI scores ${now('fm')} on hard maths and ${now('arc2')} on unfamiliar puzzles, but finishes ${now('rli')} of freelance projects, up from ${was('rli')} a year earlier.`,
tally:'scores rose in a year',way:{eci:1,task:1,rli:1,fm:1,arc2:1},tail:()=>`Each score is the best any AI has reached on that published test. The maths and puzzle tests are near 100%, so they will soon have no room to show progress. In the freelance test, people judge whether each project would pass as paid work.`,
mind:'Epoch\u2019s overall ability index sets no new high for six months.',cs:[
C('eci','Many AI tests combined into one score','Epoch Capabilities Index, best model. GPT-5 = 150. Axis starts at 100',n(0),'Epoch AI',EP+'benchmarks','m',{min:100,step:1,pt:1}),
C('task','Longest software task AI can finish','Hours it would take a skilled person. AI succeeds half the time. Latest is a rough estimate: METR\u2019s 95% range is '+n(0)(D.task.low)+' to '+n(0)(D.task.high)+' hours',hrs,'METR','https://metr.org/blog/2026-11-20-q4-2026-capability-update/','m',{step:1,rare:1,rough:1}),
C('rli','Real freelance projects done to an acceptable standard','% of projects in the Remote Labor Index, best model',n(0,'','%'),'Center for AI Safety and Scale AI, via Epoch AI',EP+'benchmarks/rli','m',{step:1,pt:1}),
C('fm','Hard maths problems solved','% of FrontierMath tiers 1 to 3, university level and beyond, best model',n(0,'','%'),'Epoch AI',EP+'benchmarks','m',{step:1,pt:1,max:100}),
C('arc2','Unfamiliar puzzles solved','% of ARC-AGI-2 pattern puzzles, best model',n(0,'','%'),'ARC Prize, via Epoch AI',EP+'benchmarks','m',{step:1,pt:1,max:100})]},
{id:'inputs',nm:'What feeds it',claim:()=>`The world\u2019s stock of AI computing power is ${times('chips')} what it was a year earlier. OpenAI and Anthropic\u2019s sales are ${times('rev')} as high.`,
tally:'grew in a year',way:{chips:1,dcgw:1,rev:1,train:1},tail:()=>`Large AI data centres have ${times('dcgw')} the power capacity of a year earlier. The two companies\u2019 sales are the yearly pace each last reported, added together.`,
mind:'The stock of AI computing power grows by less than half in a year.',cs:[
C('chips','AI computing power delivered since 2022','Added up, and counted as millions of Nvidia H100 chips. Estimate',n(1,'',' m'),'Epoch AI',EP+'data/ai-chip-sales','m'),
C('dcgw','Power capacity of large AI data centres','Gigawatts, sites Epoch tracks',n(1,'',' GW'),'Epoch AI',EP+'data/data-centers','m'),
C('rev','OpenAI and Anthropic sales, added together','Billion US dollars a year. Between company reports we assume steady growth',n(0,'$',' bn'),'Epoch AI',EP+'data/ai-companies','m'),
C('train','Computing used to train the largest known AI','Trillion trillion (10²⁴) calculations. Estimate',n(0),'Epoch AI',EP+'data/ai-models','m',{step:1})]},
{id:'energy',nm:'Energy',claim:()=>`Clean electricity per person has grown ${five}% a year since ${yr('cleanpc')-5}. Reaching 4,000 kWh by 2035, our target, needs ${need}%.`,
tally:'grew in a year',way:{cleanpc:1,cleanshare:1,solar:1,elec:1},tail:()=>`The world average was ${now('cleanpc')} kWh a person in ${yr('cleanpc')}. Solar is the fastest riser here. At the recent pace the average would reach about ${reach} kWh by 2035. <a href="#about">Where our target comes from</a>.`,
mind:'Clean electricity per person grows by 9% in a year.',cs:[
C('cleanpc','Clean electricity per person','Renewables and nuclear, kWh a year, world average',n(0),'Ember, World Bank','https://ember-energy.org/data/yearly-electricity-data/','y'),
C('cleanshare','Clean share of electricity','Renewables and nuclear, % of world generation',n(1,'','%'),'Ember','https://ember-energy.org/data/yearly-electricity-data/','y',{pt:1}),
C('solar','Solar electricity','TWh a year, world',n(0),'Ember','https://ember-energy.org/data/yearly-electricity-data/','y',{no:1}),
C('elec','People with electricity','% of world population',n(1,'','%'),'World Bank',WB+'EG.ELC.ACCS.ZS','y',{pt:1})]},
{id:'work',nm:'Work and research',claim:()=>`${now('aiack')} of maths, physics and statistics papers now say they used AI, up from ${n(0,'','%')(ago('aiack')[1])} a year earlier. The share of US workers who used it for work in the past week fell from ${was('genai')} to ${now('genai')}.`,
tally:'moved the way AI would push them',way:{aiack:1,prod:1,lab:-1,genai:1,soft:-1},tail:()=>`Those three: more papers using AI, more output per hour, and a smaller share of output going to workers, though that share was falling long before AI. The other two moved the other way: fewer workers used AI than a year ago, after a peak of ${n(0,'','%')(Math.max(...S.genai.map(p=>p[1])))}, and software job adverts are up.`,
mind:'Over one year, AI use rises in papers and at work, output per hour rises, and workers\u2019 share and software adverts both fall.',cs:[
C('aiack','Papers that say they used AI','% of new maths, physics and statistics papers on arXiv',v=>n(v<10?1:0,'','%')(v),'Epoch AI',EP+'data/ai-research-use','m',{pt:1}),
C('prod','Output per hour worked','US businesses outside farming, 2017 = 100',n(1),'US BLS, via FRED',FR+'OPHNFB','q'),
C('lab','Share of output paid to workers','US businesses outside farming, 2017 = 100',n(1),'US BLS, via FRED',FR+'PRS85006173','q'),
C('genai','Workers who used generative AI for work last week','% of employed US adults aged 18 to 64, survey',n(0,'','%'),'Real-Time Population Survey, via FRED',FR+'RPSGENAIUSAGESHARELWWORK','q',{pt:1,no:1}),
C('soft','Job adverts for software developers','US, on Indeed. 1 Feb 2020 = 100',n(0),'Indeed Hiring Lab','https://github.com/hiring-lab/job_postings_tracker','m',{no:1})]},
{id:'holders',nm:'Who holds it',claim:()=>`${esc(D.owner)} alone owned about ${now('top1')} of the world\u2019s AI computing power in ${mon(S.top1.at(-1)[0],1)}, up from ${was('top1')} a year earlier.`,
tally:'show AI concentrating',way:{top1:1,top5:1,opengap:1,online:-1,gap:1},tail:()=>`The five largest owners held ${now('top5')}, and the best AI has pulled further ahead of free-to-download AI. The other two show access spreading: ${now('online')} of people are online, and the World Bank estimates that incomes worldwide are slightly closer to $28 a day.`,
mind:'The largest owner falls below 20% of the world\u2019s AI computing power.',cs:[
C('top1','AI computing power owned by '+D.owner+', the largest owner','% of world total. Estimate',n(0,'','%'),'Epoch AI',EP+'data/ai-chip-owners','m',{pt:1}),
C('top5','AI computing power owned by the five largest owners','% of world total, counting Chinese firms as one. Estimate',n(0,'','%'),'Epoch AI',EP+'data/ai-chip-owners','m',{pt:1,no:1}),
C('opengap','Best AI\u2019s lead over free-to-download AI','Gap in points on Epoch\u2019s ability index, counting AI with limited release. Our calculation',n(0),'Epoch AI',EP+'benchmarks','m',{pt:1}),
C('online','People online','% of world population',n(0,'','%'),'ITU, World Bank',WB+'IT.NET.USER.ZS','y',{pt:1}),
C('gap','Prosperity Gap','How many times incomes must grow, on average, to reach $28 a day. World',n(1,'',' times'),'World Bank','https://pip.worldbank.org/','y',{est:D.nowcast})]},
{id:'life',nm:'Human life',claim:()=>`World life expectancy reached ${now('life')} years in ${yr('life')}, up from ${was('life')}. None of our health data goes past 2025, too early to show AI\u2019s effect.`,
tally:'improved in the latest year',way:{life:1,hale:1,u5:-1,pov:-1,old75:-1},tail:()=>`Healthy years left at 60 improved to ${now('hale')}, but were ${n(1)(at('hale',2019.6)[1])} in 2019, before the pandemic.`,
more:'<b>How big a leap would doubling be?</b> Halving US death rates at every age would lift life expectancy there from 79.0 to 86.8 years. Reaching 152, about double today\u2019s world average, would mean cutting the risk of dying at 85 by more than 97%, if ageing slowed evenly at every age. Our calculation from the <a href="https://www.cdc.gov/nchs/data/nvsr/nvsr75/nvsr75-05.pdf">CDC\u2019s 2024 life table</a>, following <a href="https://x.com/bruce_lambert/status/2136116345775219124">Bruce L. Lambert</a>.',mind:'One of the four world measures improves at twice its 2009 to 2019 pace, beyond catching up on pandemic losses.',cs:[
C('life','Life expectancy','Years at birth, world',n(1),'World Bank',WB+'SP.DYN.LE00.IN','y'),
C('hale','Healthy years left at 60','Average years in good health still ahead, world. WHO model',n(1),'WHO','https://www.who.int/data/gho/data/indicators/indicator-details/GHO/healthy-life-expectancy-(hale)-at-age-60-(years)','y',{no:1}),
C('u5','Deaths before age five','Per 1,000 births, world',n(0),'World Bank',WB+'SH.DYN.MORT','y'),
C('pov','People in extreme poverty','% living on under $3 a day',n(1,'','%'),'World Bank',WB+'SI.POV.DDAY','y',{pt:1}),
C('old75','US deaths at ages 75 to 84','Per 1,000 people that age, over 12 months. Provisional',n(1),'US CDC','https://data.cdc.gov/d/489q-934x','q')]},
{id:'planet',nm:'The planet',claim:()=>`Carbon dioxide emissions hit a record ${now('co2')} billion tonnes in ${yr('co2')}. Forest shrank to ${n(1)(at('forest',9999)[1])}% of the world\u2019s land.`,
tally:'got worse in the latest year',way:{co2:1,forest:-1,grid:1,pm:1},tail:()=>`Air pollution also rose slightly in ${yr('pm')}, though it is below its 2005 level. Electricity is the exception: each unit now carries less carbon.`,
mind:'Carbon dioxide emissions fall two years running.',cs:[
C('co2','Carbon dioxide emissions','Billion tonnes a year, fossil fuels and cement',n(1),'Global Carbon Budget, via OWID','https://ourworldindata.org/datasets/emissions/owid-co2','y'),
C('forest','Land under forest','% of world land',n(2,'','%'),'FAO, via World Bank',WB+'AG.LND.FRST.ZS','y',{pt:1}),
C('grid','Carbon in each unit of electricity','Grams of CO₂ equivalent per kWh, world',n(0),'Ember','https://ember-energy.org/data/yearly-electricity-data/','y',{no:1}),
C('pm','Fine particles in the air','PM2.5 an average person breathes, micrograms per cubic metre, world',n(1),'World Bank',WB+'EN.ATM.PM25.MC.M3','y',{no:1})]}];
const dec=s=>{const d=new Date(s+'T00:00Z'),y=d.getUTCFullYear();return y+(d-Date.UTC(y,0,1))/864e5/365.25},END=Math.max(dec(D.refreshed),...G.flatMap(g=>g.cs).filter(c=>c.p!='y').map(c=>S[c.k].at(-1)[0])),LAST=Math.floor(END)+1,GPT=2022.912;
const $=i=>document.getElementById(i);
const t0=2019; // where every chart and the date bar start
let t=END,open=-1,live=[],timer=0;
const mon=(x,full)=>new Date(Date.UTC(Math.floor(x),0,1)+Math.round((x%1)*365.25)*864e5).toLocaleString('en-GB',{month:full?'long':'short',year:'numeric',timeZone:'UTC'}).replace('Sept ','Sep ');
const per=(c,x)=>(c.est&&x>=c.est?'estimate for ':'')+(c.p=='y'?Math.floor(x):c.p=='q'?'Q'+(Math.floor((x%1)*4)+1)+' '+Math.floor(x):mon(x));
// latest reading at or before a date; annual figures count from the start of their year
const at=(k,x)=>{let r=null;for(const p of S[k]){if(p[0]<=x+1e-6)r=p;else break}return r};
const read=(c,x)=>{const s=S[c.k],off=c.p=='y'?-.5:0;let r=null;for(const p of s){if(p[0]+off<=x+1e-6)r=p;else break}return r};
// The year's change. Ordinary series compare the latest reading with the one a year earlier, give or take 11 days.
// Records (best so far) compare from today, with no give, so a record that stops moving stops counting as growth.
const edge=c=>c.step&&!c.rare?END:S[c.k].at(-1)[0],slack=c=>c.step?0:.03;
const yearBack=(c,n=1)=>at(c.k,edge(c)-n+slack(c));
const change=(c,p,q)=>{if(!p||!q||!c.step&&(q===p||p[0]-q[0]>1.6))return null;const a=p[1],b=q[1];return c.pt?a-b:b>0?(a/b-1)*100:null};
const dtx=(c,d)=>{if(d==null)return'';const a=Math.abs(d),s=d<0?'−':'+';
 if(c.pt){const z=a>=10?0:a>=.095?1:2;return a<.005?'no change':s+a.toFixed(z)+(c.f(1).includes('%')?' points':' pts')}
 return d>=100?'×'+(d/100+1).toFixed(d>=1900?0:1):a<.05?'no change':s+a.toFixed(a>=10?0:1)+'%'};
const pace=(c)=>{const p=S[c.k].at(-1),q=yearBack(c),a=change(c,p,q),b=q&&q!==p?change(c,q,c.step?yearBack(c,2):at(c.k,q[0]-1+.03)):null;
 let w='';if(a!=null&&b!=null){if(Math.abs(a)<1e-9&&Math.abs(b)<1e-9)w='steady';else if(a*b<0)w='reversed';else w=Math.abs(a)>1.15*Math.abs(b)?'faster':Math.abs(a)<.85*Math.abs(b)?'slower':'steady'}
 return{a,b,w:!w?'too new':c.rough?'unclear':w}};
// speed: size of the change over the year to x, up or down, on one scale for every measure.
// 0 = 1% a year or less, 1 = doubling or halving in a year. null = no reading a year earlier.
const val=(c,x)=>{const s=S[c.k];if(x<s[0][0]-1e-6)return null;if(c.step)return at(c.k,x)[1];
 for(let i=1;i<s.length;i++)if(x<=s[i][0]){const a=s[i-1],b=s[i];return a[1]+(x-a[0])/(b[0]-a[0])*(b[1]-a[1])}return s.at(-1)[1]};
const speed=(c,x)=>{if(c.min)return null;const b=val(c,x),a=val(c,x-1);if(a==null||b==null)return null;if(a<=0)return b>0?1:0;
 const v=Math.abs(Math.log(b/a));return Math.max(0,Math.min(1,Math.log(Math.max(v,1e-9)/.01)/Math.log(Math.LN2/.01)))};
const tint=z=>z==null?'var(--mu)':z<.5?'color-mix(in oklab,var(--mid) '+(z*200).toFixed(0)+'%,var(--cold))':'color-mix(in oklab,var(--hot) '+(z*200-100).toFixed(0)+'%,var(--mid))';
const esc=s=>s.replace(/[&<>"]/g,m=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[m]));
function plot(svg,c,h,o={}){
 const w=Math.max(80,svg.clientWidth||svg.parentNode.clientWidth),L=o.bare?3:o.big?46:40,R=6,T=o.bare?4:16,B=o.bare?4:18;
 const all=S[c.k],lo=c.min||0,pre=at(c.k,t0),vis=all.filter(p=>p[0]>=t0),mx=Math.max(...vis.map(p=>p[1]),pre&&c.step?pre[1]:0);
 const st=[1,1.5,2,2.5,3,4,5,6,8,10],top=(()=>{if(c.max)return c.max;const r=mx-lo,e=10**Math.floor(Math.log10(r));return lo+e*(st.find(s=>s*e>=r*1.02)||10)})();
 const X=x=>L+(x-t0)/(LAST-t0)*(w-L-R),Y=y=>h-B-(y-lo)/(top-lo)*(h-T-B);
 let pts=vis.map(p=>[X(p[0]),Y(p[1])]);
 if(c.step){const q=[];let last=pre?Y(pre[1]):null;if(last!=null)q.push([X(t0),last]);for(const p of pts){if(last!=null)q.push([p[0],last]);q.push(p);last=p[1]}pts=q}
 else{const i=all.findIndex(p=>p[0]>=t0);if(i>0){const a=all[i-1],b=all[i],f=(t0-a[0])/(b[0]-a[0]);pts.unshift([X(t0),Y(a[1]+f*(b[1]-a[1]))])}}
 const P=q=>q.map((p,i)=>(i?'L':'M')+p[0].toFixed(1)+' '+p[1].toFixed(1)).join('');
 let line='<path class="l" d="'+P(pts)+'"/>';
 if(c.est){const k=pts.length-(all.at(-1)[0]-c.est+.5|0)-1;line='<path class="l" d="'+P(pts.slice(0,k))+'"/><path class="l dash" d="'+P(pts.slice(k-1))+'"/>'}
 if(o.heat){const e=all.at(-1)[0],b=Math.max(t0,all[0][0]),n=Math.max(2,Math.ceil((e-b)*12)),id='h-'+c.k;let from=null,st='';
  for(let i=0;i<=n;i++){const x=b+(e-b)*i/n,z=speed(c,c.step?Math.min(e,x+.09):x);if(z==null)continue;if(from==null)from=x;st+='<stop offset="'+((x-b)/(e-b)*100).toFixed(2)+'%" style="stop-color:'+tint(z)+'"/>'}
  const d=P(pts),cut=X(from??LAST+1);
  line='<defs><linearGradient id="'+id+'" gradientUnits="userSpaceOnUse" x1="'+X(b)+'" x2="'+X(e)+'" y1="0" y2="0">'+st+'</linearGradient><clipPath id="a'+id+'"><rect x="0" y="0" width="'+cut+'" height="'+h+'"/></clipPath><clipPath id="b'+id+'"><rect x="'+cut+'" y="0" width="'+w+'" height="'+h+'"/></clipPath></defs>'+
  '<path class="l'+(c.min?'':' new')+'" clip-path="url(#a'+id+')" d="'+d+'"/>'+(from==null?'':'<path class="l" clip-path="url(#b'+id+')" style="stroke:url(#'+id+')" d="'+d+'"/>')}
 const tick=v=>{const s=v.toLocaleString('en-GB',{maximumFractionDigits:2});return s};
 let ax='';
 if(!o.bare){const mid=(lo+top)/2;ax='<line class="g" x1="'+L+'" x2="'+(w-R)+'" y1="'+Y(top)+'" y2="'+Y(top)+'"/>'+(o.big?'<line class="g" x1="'+L+'" x2="'+(w-R)+'" y1="'+Y(mid)+'" y2="'+Y(mid)+'"/><text x="'+(L-7)+'" y="'+(Y(mid)+4)+'" text-anchor="end">'+tick(mid)+'</text>':'')+
 '<text x="'+(L-5)+'" y="'+(Y(top)+4)+'" text-anchor="end">'+tick(top)+'</text><text x="'+(L-5)+'" y="'+(Y(lo)+1)+'" text-anchor="end">'+lo+'</text>';
 const ys=[2019,2022,2025];if(o.big&&w>420){ys.length=0;for(let y=Math.ceil(t0);y<LAST;y++)ys.push(y)}
 ax+=ys.map(y=>'<text x="'+X(y)+'" y="'+(h-3)+'"'+(y-t0<.5?'':' text-anchor="middle"')+'>'+y+'</text>').join('')}
 svg.setAttribute('height',h);svg.setAttribute('viewBox','0 0 '+w+' '+h);
 svg.innerHTML=ax+(o.bare&&!o.zero?'':'<line class="z" x1="'+L+'" x2="'+(w-R)+'" y1="'+Y(lo)+'" y2="'+Y(lo)+'"/>')+'<line class="ev" x1="'+X(GPT)+'" x2="'+X(GPT)+'" y1="'+(o.full?0:T-4)+'" y2="'+(o.full?h:h-B)+'"/>'+(o.big?'<text x="'+(X(GPT)+5)+'" y="'+(T+8)+'">ChatGPT launch</text>':'')+line+'<line class="cu" y1="'+(o.full?0:T-6)+'" y2="'+(o.full?h:h-B)+'"/><circle class="d" r="'+(o.big?5:3.6)+'"/>';
 const cu=svg.querySelector('.cu'),d=svg.querySelector('.d');
 return()=>{const p=read(c,t),x=X(Math.max(t0,Math.min(t,LAST)));cu.setAttribute('x1',x);cu.setAttribute('x2',x);
  if(!p){d.style.display='none';return}
  let px=p[0],py=p[1];const end=all.at(-1)[0];
  if(c.step&&t<=end)px=Math.max(t0,t);
  d.style.display=px<t0?'none':'';if(o.heat&&!c.min)d.style.setProperty('--dc',tint(speed(c,Math.min(px,end))));d.classList.toggle('old',t-end>(c.p=='y'?1:.35));d.setAttribute('cx',X(px));d.setAttribute('cy',Y(py))}}
const hold=(svg)=>{const go=e=>{const r=svg.getBoundingClientRect(),v=svg._L;const x=(e.clientX-r.left-v.L)/(r.width-v.L-6);if(e.pointerType=='touch'||e.type!='pointerleave')set(t0+Math.max(0,Math.min(1,x))*(LAST-t0))};
 svg.addEventListener('pointermove',go);svg.addEventListener('pointerdown',go);svg.addEventListener('pointerleave',e=>{if(e.pointerType!='touch')set(END)})};
function chart(el,c,h,o={}){const svg=el.querySelector('svg');svg._L={L:o.bare?3:o.big?46:40};if(!o.dead)hold(svg);
 const rec={svg,c,h,o,up:null,v:el.querySelector('.v'),dl:el.querySelector('.dl')};live.push(rec)}
const find=k=>G.flatMap(g=>g.cs).find(c=>c.k==k);
// figures inside the headlines come from the data, so they stay current. The refresh checks the wording around them.
// readings in a headline take the accent colour; years stay plain
const pop=s=>s.replace(/\d+(?:[.,]\d+)*%?/g,x=>/^(19|20)\d\d$/.test(x)?x:'<span class="hn">'+x+'</span>');
const ago=k=>yearBack(find(k)),now=k=>find(k).f(S[k].at(-1)[1]),was=k=>find(k).f(ago(k)[1]),yr=k=>Math.floor(S[k].at(-1)[0]),times=k=>(S[k].at(-1)[1]/ago(k)[1]).toFixed(1)+' times';
const cp=S.cleanpc.at(-1),five=(((cp[1]/at('cleanpc',cp[0]-5)[1])**.2-1)*100).toFixed(1),reach=(Math.round(cp[1]*(1+five/100)**(2035-yr('cleanpc'))/100)*100).toLocaleString('en-GB'),need=(((4000/cp[1])**(1/(2035-yr('cleanpc')))-1)*100).toFixed(1);
for(const g of G){g.claim=g.claim();g.tail=g.tail();g.yes=g.cs.filter(c=>(S[c.k].at(-1)[1]-ago(c.k)[1])*g.way[c.k]>0).length}
const day=s=>{const d=new Date(s+'T00:00Z');return d.getUTCDate()+' '+d.toLocaleString('en-GB',{month:'long',timeZone:'UTC'})+' '+d.getUTCFullYear()};
// what a reader should know about how a chart is kept up to date; empty when it simply updates
const state=c=>{const s=D.state[c.k];if(s.failed)return'Snapshot from '+day(s.on);if(c.rare)return'From METR\u2019s report of '+day(D.task.report);if(c.k=='online'&&D.typed)return D.typed+' figure typed in by hand';if(c.k=='gap'&&S.gap.at(-1)[0]>=c.est)return'Projected, not measured, from '+c.est;return''};
const fresh=()=>{const all=G.flatMap(g=>g.cs),snap=all.filter(c=>state(c).startsWith('Snapshot')),rare=all.filter(c=>c.rare&&!state(c).startsWith('Snapshot')),hand=all.filter(c=>state(c).endsWith('by hand')),n=all.length-snap.length-rare.length-hand.length,list=a=>a.map(c=>'<b>'+esc(c.t)+'</b>').join(', ');
 return'<p class="note">Figures last pulled on '+day(D.refreshed)+'. '+n+' of '+all.length+' charts update from their sources each time this page is rebuilt.'+(rare.length?' Updated when METR publishes a new report: '+list(rare)+'.':'')+(hand.length?' Latest figure typed in by hand: '+list(hand)+'.':'')+(snap.length?' Still showing an older snapshot: '+list(snap)+'.':'')+' A chart that is not updating says so beside its name.</p>'};
const flag=g=>{const v=D.verdict[g.id];return v.broken?'New figures may no longer fit this headline.':v.met?'Our test for changing this headline has been met.':''};
function table(){const key=x=>'<div class="key"><b>'+x+'</b> 1% a year or less <span class="bar"></span> doubles or halves in a year. Red means fast, not bad.'+(open<0?' <span class="nokey"><span class="nob"></span> no speed to show.</span> Headlines describe the latest data.':'')+'</div>',V=$('v-table');
 if(open<0){V.innerHTML='<p class="do"><b><em><span class="mouse">Click</span><span class="touch">Tap</span></em> a headline to see its charts, or drag the date to move every chart at once.</b><span class="mouse"> Hover over a pill for a quick look at one measure.</span></p>'+key('Each pill is one measure, coloured by its speed, up or down:')+'<div class="heads">'+G.map((q,i)=>'<a href="#'+q.id+'" id="head'+i+'"><b style="view-transition-name:h-'+q.id+'">'+pop(q.claim)+'</b><span class="ticks" aria-hidden="true">'+q.cs.map(c=>'<i data-k="'+c.k+'"></i>').join('')+'</span><small>'+q.yes+' of '+q.cs.length+' '+q.tally+(flag(q)?'<br><span class="warn">Headline under review</span>':'')+'</small><span class="go" aria-hidden="true"><span>Charts</span> →</span></a>').join('')+fresh()+'</div>';return}
 const g=G[open];V.innerHTML='<a class="back" id="back" href="#all"><i aria-hidden="true">←</i><span>All seven headlines</span></a><h1 class="one" style="view-transition-name:h-'+g.id+'">'+pop(g.claim)+'</h1><p class="sub"><b>'+g.yes+' of '+g.cs.length+' '+g.tally+'.</b> '+g.tail+' <b>What would change our mind:</b> '+g.mind+(flag(g)?' <span class="warn">'+flag(g)+'</span>':'')+'</p>'+
 key('Line colour is speed, up or down:')+
 '<div role="table" aria-label="Measures"><div class="th" role="row">'+['Measure','Dashed line: ChatGPT launch','Value on this date','Data from','Change in latest year','Change in year before','Change is now'].map(x=>'<span role="columnheader">'+x+'</span>').join('')+'</div>'+
 g.cs.map(c=>{const p=pace(c);return'<div class="tr c" role="row" data-k="'+c.k+'"><span role="cell"><a class="ct" href="'+c.l+'" title="'+esc('Source: '+c.s)+'">'+esc(c.t)+'</a> <span class="un">'+esc(c.u)+'</span>'+(state(c)?'<span class="un st">'+state(c)+'</span>':'')+'</span><span role="cell"><svg role="img" aria-label="'+esc(c.t)+'"></svg></span><span role="cell" class="nw"></span><span role="cell" class="pd"></span><span role="cell">'+(dtx(c,p.a)||'–')+'</span><span role="cell" class="o">'+(dtx(c,p.b)||'–')+'</span><span role="cell" class="'+(p.w=='faster'?'fast':'o')+'">'+p.w+'</span></div>'}).join('')+'</div>'+
 '<div class="th yrs"><span></span><span><svg id="yrs" height="16" aria-hidden="true"></svg></span></div>'+
 (g.more?'<p class="sub more">'+g.more+'</p>':'')+
 '<p class="note">'+(g.id=='ability'?'Epoch\u2019s overall index starts at 100 and has no true zero, so it has no percentage speed and stays uncoloured. The other lines start from zero.':'Every line starts from zero.')+' The first year of a line is dotted, because there is no earlier year to compare it with. On a wide screen, the last column compares the latest two years: faster and slower mean at least 15% more or less change, and reversed means the direction flipped. Unclear means the latest reading is too rough to say. Measure names link to their sources. Every chart here updates unless it says otherwise beside its name.</p>';
 V.querySelectorAll('.tr').forEach(e=>{chart(e,find(e.dataset.k),84,{bare:1,full:1,heat:1});const r=live.at(-1);r.nw=e.querySelector('.nw');r.pd=e.querySelector('.pd')})}
const years=()=>{const s=$('yrs');if(!s||!s.clientWidth)return;const w=s.clientWidth,step=Math.max(1,Math.ceil(38*(LAST-t0)/w));let h='';for(let y=Math.ceil(t0);y<LAST;y+=step){const x=3+(y-t0)/(LAST-t0)*(w-9);h+='<text x="'+x+'" y="13"'+(y-t0<.5?'':' text-anchor="middle"')+'>'+y+'</text>'}s.innerHTML=h};
const draw=()=>{years();for(const r of live)r.up=plot(r.svg,r.c,r.h,r.o);tickAll()};
function tickAll(){$('when').textContent=t>=END-.01?'Latest':mon(t);$('slide').value=t;$('slide').style.setProperty('--p',(t-t0)/(END-t0));$('slide').setAttribute('aria-valuetext',$('when').textContent);$('now').hidden=t>=END-.01;
 document.querySelectorAll('.ticks i').forEach(e=>{const c=find(e.dataset.k),x=Math.min(t,S[c.k].at(-1)[0]),z=t<S[c.k][0][0]?null:speed(c,x);e.className=z==null?'none':'';e.style.setProperty('--c',tint(z))});
 for(const r of live){r.up&&r.up();const p=read(r.c,t),tx=p?r.c.f(p[1]):'no data yet';
    if(r.nw){r.nw.textContent=p?tx:'–';r.nw.insertAdjacentHTML('beforeend','<small>'+(p?r.c.p=='y'?Math.floor(p[0]):per(r.c,p[0]).replace('estimate for ',''):'')+'</small>');r.pd.textContent=p?(r.c.p=='y'?Math.floor(p[0]):r.c.p=='q'?per(r.c,p[0]):mon(p[0])):''}}}
// hovering a pill names its measure and draws its chart, with the figure on the chosen date and, at the latest date, the year's change
const tip=document.createElement('div');tip.className='brick-tip c';tip.hidden=true;tip.setAttribute('aria-hidden','true');document.body.append(tip);
// units for figures that carry none in the table, where the line under the name gives them
const UNIT={eci:' on Epoch\u2019s index',chips:' H100 chips\u2019 worth',train:' trillion trillion calculations',cleanpc:' kWh a year',solar:' TWh a year',prod:' (2017 = 100)',lab:' (2017 = 100)',soft:' (Feb 2020 = 100)',opengap:' points on Epoch\u2019s index',life:' years',hale:' years',u5:' per 1,000 births',old75:' per 1,000 people',co2:' billion tonnes',grid:' g of CO₂ per kWh',pm:' µg per cubic metre'};
const untip=()=>{tip.hidden=true};
$('v-table').addEventListener('pointerover',e=>{const b=e.target.closest('.ticks i');if(!b||e.pointerType=='touch')return untip();
 const c=find(b.dataset.k),p=read(c,t),d=t>=END-.01?dtx(c,pace(c).a):'';
 tip.innerHTML='<b>'+esc(c.t)+'</b><span>'+(p?c.f(p[1])+(UNIT[c.k]||'')+', '+per(c,p[0])+(d?'</span><span>'+d+' in a year':''):'No data yet')+'</span><svg></svg>';tip.hidden=false;
 plot(tip.querySelector('svg'),c,118,{heat:1})();
 const r=b.getBoundingClientRect(),w=tip.offsetWidth,h=tip.offsetHeight;
 tip.style.left=Math.max(8,Math.min(document.documentElement.clientWidth-w-8,r.left+r.width/2-w/2))+'px';tip.style.top=(r.top-h-9<4?r.bottom+9:r.top-h-9)+'px'});
$('v-table').addEventListener('pointerleave',untip);addEventListener('scroll',untip,{passive:true});addEventListener('hashchange',untip);
let raf=0;function set(x){t=Math.min(END,x);if(!raf)raf=requestAnimationFrame(()=>{raf=0;tickAll()})}
function stop(){clearInterval(timer);timer=0;$('play').textContent='Play from the start'}
function show(){live=[];$('intro').hidden=open>=0;document.title=(open<0?'':G[open].nm+' · ')+'Foothills';$('slide').min=t0;$('slide').max=END;
 table();draw()}
$('slide').addEventListener('input',e=>{stop();set(+e.target.value)});
$('now').onclick=()=>{stop();set(END)};
$('play').onclick=()=>{if(timer)return stop();$('play').textContent='Pause';t=t0;timer=setInterval(()=>{if(t>=END-.02){stop();set(END)}else set(t+1/12)},90)};
let homeY=0;
// links to the sections below the charts (#about, #sources) just scroll there
const aside=()=>location.hash.length>1&&location.hash!='#all'&&!G.some(g=>'#'+g.id==location.hash);
const route=e=>{const o0=open,first=!e;
 const go=()=>{if(aside())return first?show():0;open=G.findIndex(g=>'#'+g.id==location.hash);if(o0<0&&open>=0)homeY=scrollY;show();
  if(!first){if(open<0){scrollTo(0,homeY);$('head'+o0)?.focus({preventScroll:true})}else{scrollTo(0,0);$('back').focus({preventScroll:true})}}};
 if(!first&&!aside()&&document.startViewTransition&&!matchMedia('(prefers-reduced-motion:reduce)').matches)document.startViewTransition(go);else go()};
addEventListener('keydown',e=>{if(e.key!='Escape')return;untip();if(open>=0)location.hash='all'});
// The reading list sits beside the title on wide screens and below the headlines on the rest.
const narrow=matchMedia('(max-width:1399px)'),shelve=()=>narrow.matches?document.querySelector('main .foot').before($('reading')):$('intro').append($('reading'));narrow.addEventListener('change',shelve);shelve();
addEventListener('hashchange',route);let W=innerWidth;addEventListener('resize',()=>{if(innerWidth!=W){W=innerWidth;draw()}});
document.fonts?.ready.then(draw);route();if(aside())document.getElementById(location.hash.slice(1))?.scrollIntoView();
}
