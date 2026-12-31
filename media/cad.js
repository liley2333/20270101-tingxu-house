'use strict';
const by=id=>document.getElementById(id),svg=by('canvas'),paper=by('paper'),mark=by('markers'),which=by('which');
const names=['总平面','南庭院放大','地下层','一层','二层','三层与露台','立面与剖面','给排水示意'];
const defs={'A-SITE':['地界','#486854',24],'A-GRID':['定位','#96aa9f',14],'L-PLANT':['绿化','#678d50',17],'A-FURN':['家具铺装','#6a7d79',15],'A-ELEV':['立剖面','#374944',20],'A-STAIR':['楼梯','#405e53',18],'A-WALL':['墙体','#20312b',20],'A-GLAZ':['门窗','#137d79',21],'A-DOOR':['开启','#a6552d',18],'P-WATER':['给水','#23659e',52],'P-STORM':['雨水','#148576',52],'P-WASTE':['污水','#b1552b',52],'A-DIMS':['尺寸','#615843',16],'A-NOTE':['文字','#16362a',22]};
let sheet=0,unit=1,base=1,x=0,y=0,measure=false,points=[],anchors=[],pointers=new Map(),tap;
function tag(type,attrs,parent,content){
 const el=document.createElementNS('http://www.w3.org/2000/svg',type);
 for(const [name,val] of Object.entries(attrs))el.setAttribute(name,val);
 if(content!==undefined)el.textContent=content;parent.append(el);return el
}
function build(i){
 sheet=i;which.value=i;by('name').textContent=which.options[i].text;
 [...by('sheets').children].forEach((e,j)=>e.classList.toggle('chosen',i===j));
 history.replaceState(null,'','#'+(i+1));paper.replaceChildren();by('layers').replaceChildren();anchors=[];
 for(let [layer,[label,c,width]] of Object.entries(defs)){
  let data=drawings[i][layer];if(!data)continue;
  let g=tag('g',{stroke:c,fill:'none','stroke-width':width,'stroke-linecap':'round','stroke-linejoin':'round'},paper);
  let row=document.createElement('label');row.innerHTML='<input type="checkbox" checked><i style="background:'+c+'"></i>'+label+'<small>'+layer+'</small>';
  row.firstChild.onchange=ev=>g.style.display=ev.target.checked?'':'none';by('layers').append(row);
  for(let d of data){
   if(d[0]==='t'){
    tag('text',{transform:'translate('+d[1]+','+d[2]+') rotate('+d[4]+')','text-anchor':'middle','dominant-baseline':'central','font-size':d[3],'font-weight':layer==='A-DIMS'?400:600,fill:c},g,d[5]);continue
   }
   let [,closed,dash,a]=d;
   let attrs={points:a.join(' ')};
   if(layer==='A-WALL'&&closed)attrs.fill=c;
   if(dash)attrs['stroke-dasharray']='90 60';
   tag(closed?'polygon':'polyline',attrs,g);
   if(!['A-DIMS','A-NOTE'].includes(layer)&&a.length<=16)for(let j=0;j<a.length;j+=2)anchors.push([a[j],a[j+1],g])
  }
 }
 reset();fit()
}
function fit(){
 let b=paper.getBBox();x=b.x+b.width/2;y=b.y+b.height/2;
 base=unit=Math.max(b.width/svg.clientWidth,b.height/svg.clientHeight)*1.13;render()
}
function render(){
 let w=svg.clientWidth*unit,h=svg.clientHeight*unit;svg.setAttribute('viewBox',[x-w/2,y-h/2,w,h].join(' '));mark.replaceChildren();
 if(points.length===2){
  let [a,b]=points;tag('line',{x1:a[0],y1:a[1],x2:b[0],y2:b[1],stroke:'#d44a21','stroke-width':unit*2.2},mark)
 }
 for(let a of points)tag('circle',{cx:a[0],cy:a[1],r:unit*5,fill:'#c0441b',stroke:'white','stroke-width':1.6*unit},mark)
}
function local(p){const r=svg.getBoundingClientRect();return [p[0]-r.left-r.width/2,p[1]-r.top-r.height/2]}
function zoom(r,at=[0,0]){const n=Math.max(base/42,Math.min(base*1.6,unit/r));x+=at[0]*(unit-n);y+=at[1]*(unit-n);unit=n;render()}
function reset(){
 points=[];by('readout').textContent=measure?'点选起点 · 靠近端点可吸附':'1∶1 模型空间　/　毫米';mark.replaceChildren()
}
function pick(p){
 if(points.length===2)reset();let a=local(p),v=[x+a[0]*unit,y+a[1]*unit],dist=10*unit,q=v;
 for(let t of anchors){
  if(t[2].style.display==='none')continue;let l=Math.hypot(t[0]-v[0],t[1]-v[1]);if(l<dist){q=t;dist=l}
 }
 points.push(q);by('readout').textContent=points.length===1?'点选终点':'约 '+Math.round(Math.hypot(points[0][0]-q[0],points[0][1]-q[1])).toLocaleString()+' mm';render()
}
function touch(){
 let [a,b]=pointers.values();return !b?[...a,0]:[(a[0]+b[0])/2,(a[1]+b[1])/2,Math.hypot(b[0]-a[0],b[1]-a[1])]
}
svg.onpointerdown=e=>{by('menu').classList.remove('show');svg.setPointerCapture(e.pointerId);pointers.set(e.pointerId,[e.clientX,e.clientY]);tap=pointers.size===1?touch():null};
svg.onpointermove=e=>{
 if(!pointers.has(e.pointerId))return;let prev=touch();pointers.set(e.pointerId,[e.clientX,e.clientY]);let cur=touch();
 if(tap&&Math.hypot(cur[0]-tap[0],cur[1]-tap[1])>5)tap=null;
 x-=(cur[0]-prev[0])*unit;y-=(cur[1]-prev[1])*unit;if(prev[2]>0)zoom(cur[2]/prev[2],local(cur));else render()
};
svg.onpointerup=e=>{if(tap&&measure)pick([e.clientX,e.clientY]);tap=null;pointers.delete(e.pointerId)};
svg.onlostpointercapture=e=>pointers.delete(e.pointerId);
svg.onwheel=e=>{e.preventDefault();zoom(Math.exp(-e.deltaY*.0013),local([e.clientX,e.clientY]))};
by('fit').onclick=fit;by('plus').onclick=()=>zoom(1.4);by('minus').onclick=()=>zoom(1/1.4);by('toggle').onclick=()=>by('menu').classList.toggle('show');
by('measure').onclick=()=>{measure=!measure;by('measure').classList.toggle('chosen',measure);svg.classList.toggle('measure',measure);reset()};
by('clear').onclick=reset;names.forEach((n,i)=>{let s='A–0'+(i+1),el=document.createElement('button');el.innerHTML='<span>'+s+'</span>'+n;el.onclick=()=>build(i);by('sheets').append(el);which.add(new Option(s+'  '+n,i))});
which.onchange=()=>build(+which.value);
build(Math.max(0,Math.min(7,(Number(location.hash.slice(1))||1)-1)));new ResizeObserver(fit).observe(svg);

