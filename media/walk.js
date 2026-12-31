// All bearings are clockwise from the north edge of the Blender plan.
const R=ROOMS,levels={'-1':'B1','0':'1F','1':'2F','2':'3F'},floorNames=['地下室','一层','二层','三层'];
const listByLevel=[
 ['lower','bench','store','season','plant','cinema'],
 ['p1','garden','entry','garage','hall','p2','tea','p5','kitchen','pass','wc1','office'],
 ['landing2','study','south','west','north','wc2','suite','p3','closet','bath','family'],
 ['lobby','game','gym','gallery','wash','wc3','p4']
];
const sphere=$('#sphere'),pano=$('#pano'),rad=Math.PI/180;
const pref=(k,d)=>{try{return localStorage.getItem('tingxu-'+k)??d}catch{return d}},save=(k,v)=>{try{localStorage.setItem('tingxu-'+k,v)}catch{}};
let pos=null,lon=0,lat=0,viewF=82,look=pref('look','real')==='real',quality=pref('quality',mobile?'lite':'high');
let serial=0,historyVR=[],actualQuality='',gpu=null,ctx=null,paint=null,panoData=null,pending=false,currentImage=null,hot=[],queued=null;
const fileMode=location.protocol==='file:',reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
window.panos={};window.tourBlobs={};
function button(parent,label,fn){let b=document.createElement('button');b.textContent=label;b.onclick=fn;parent.append(b);return b}
function drawSVG(parent,kind,attr,txt){const node=document.createElementNS('http://www.w3.org/2000/svg',kind);for(const [k,v] of Object.entries(attr))node.setAttribute(k,v);if(txt)node.textContent=txt;parent.append(node);return node}
function round(v){return Math.round(v*100)/100}
function floorMap(svg,f,large){
 const data=LAYOUTS[f],w=f===0?15.8:13.7,h=f===0?19.3:13.2;
 svg.setAttribute('viewBox',[(12.5-w)/2,-12.5,w,h].join(' '));svg.replaceChildren();
 const rect=(x,y,a,b,fill)=>drawSVG(svg,'rect',{x,y:-y-b,width:a,height:b,fill});
 if(f===0)rect(-1.25,-6.5,15,6.5,'#b2c7a7');
 rect(0,0,12.5,12,'#fffef9');
 for(let [x,y,a,b,k,s] of data.furn){
  const color=({veg:'#73905e',flower:'#91b478',water:'#80b7b8',deck:'#ebd6ba',floor:'#faf5e9',pave:'#e1e1db',cab:'#d5c0a7'})[k]||'#e8ddce';
  if(s==='cyl')drawSVG(svg,'ellipse',{cx:x,cy:-y,rx:a/2,ry:b/2,fill:color});
  else rect(x-a/2,y-b/2,a,b,color)
 }
 for(let [x,y,X,Y,t] of data.walls)drawSVG(svg,'line',{x1:x,y1:-y,x2:X,y2:-Y,'stroke-width':Math.max(t,.065),stroke:t>.1?'#344641':'#4a928e'});
 for(let j=0;j<10;j++)rect(3.88,7.89+j*.27,2.63,.068,'#879a90');
 if(f===2)rect(.02,.03,12.46,.055,'#676451');
 if(f===0){rect(-1.2,-6.5,1.3,.1,'#354941');rect(5.62,-6.5,8.1,.1,'#354941')}
 if(f===R[pos].f){
  const cur=R[pos];let aim=drawSVG(svg,'g',{class:'aim','pointer-events':'none'});
  drawSVG(aim,'path',{d:'M0,0 L-1.5,-2.4 Q0,-3.28 1.5,-2.4 Z',fill:'#ef8228',opacity:.53});
  drawSVG(aim,'path',{d:'M0,-1.55 L-.32,-.78 L.32,-.78 Z',fill:'#96451e'});
 }
 let nodes=listByLevel[f+1].slice();nodes.sort((a,b)=>Number(a===pos)-Number(b===pos));
 for(const id of nodes){
  let {x,y,name}=R[id],active=id===pos;
  const el=drawSVG(svg,'g',{class:'node',transform:'translate('+x+','+(-y)+')'});
  if(large){
   el.setAttribute('tabindex','0');el.setAttribute('role','button');el.setAttribute('aria-label',name);
   el.onclick=()=>choose(id);el.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();choose(id)}};
   drawSVG(el,'circle',{r:.82,fill:'transparent'});
  }
  drawSVG(el,'circle',{r:large?.51:active?.62:.28,fill:active?'#c25520':'#186157',stroke:'#fff','stroke-width':.11});
  if(large)drawSVG(el,'text',{'text-anchor':'middle',y:.164,fill:'#fff','font-size':.465,'font-weight':600,'pointer-events':'none'},''+(listByLevel[f+1].indexOf(id)+1));
 }
 pointMap()
}
function pointMap(){
 if(!pos)return;let {x,y}=R[pos];
 for(let aim of pano.querySelectorAll('.aim'))aim.setAttribute('transform','translate('+x+','+(-y)+') rotate('+round(lon)+')')
}
function showMap(f){
 $('#mapPopup').hidden=false;$('#mapFloors').replaceChildren();$('#roomList').replaceChildren();
 floorNames.forEach((name,i)=>button($('#mapFloors'),name,()=>showMap(i-1)).classList.toggle('on',f===i-1));
 listByLevel[f+1].forEach((id,j)=>{
  let b=button($('#roomList'),R[id].name,()=>choose(id));
  let num=document.createElement('span');num.textContent=String(j+1).padStart(2,'0');b.prepend(num);b.classList.toggle('on',id===pos)
 });
 floorMap($('#largePlan'),f,true);$('#roomList').scrollTop=0
}
function closeMap(){$('#mapPopup').hidden=true}
for(const q of ['#location','#allRooms','#minimap'])$(q).onclick=()=>{if(pos)showMap(R[pos].f)};
$('#closeMap').onclick=closeMap;
$('#expandVR').onclick=()=>fullscreen('pano');
document.addEventListener('keydown',e=>{if(e.key==='Escape'){if(!$('#mapPopup').hidden)closeMap();else pano.classList.remove('expand')}});
function setTitle(){
 let r=R[pos];$('#floorID').textContent=levels[r.f];$('#roomName').textContent=r.name;
 $('#last').disabled=!historyVR.length;
 $('#resNote').textContent=(actualQuality==='high'?'高清 2688 × 1344':'流畅 1536 × 768')+'　/　'+(look?'写实':'原色');
 $('#look').textContent=look?'写实':'原色';$('#look').setAttribute('aria-pressed',look);
 $('#quality').value=quality
}
function destination(k){
 const a=R[pos],b=R[k];return a.f===b.f?b.name:(b.f>a.f?'上楼':'下楼')+' · '+levels[b.f]
}
function connect(){
 hot=[];$('#spots').replaceChildren();$('#routes').replaceChildren();
 let r=R[pos];
 for(const [id,[x,y]] of Object.entries(r.links)){
  const angle=Math.atan2(x-r.x,y-r.y)/rad,dist=Math.hypot(x-r.x,y-r.y);
  let b=button($('#spots'),'',()=>choose(id));
  b.className='hotspot'+(R[id].f!==r.f?' change':'');b.dataset.dest=id;
  b.setAttribute('aria-label','前往'+R[id].name);b.innerHTML='<span>'+destination(id)+'</span><i></i>';
  let chip=button($('#routes'),'',()=>choose(id));chip.dataset.dest=id;
  chip.innerHTML='<span>↑</span>'+destination(id);
  hot.push({angle,dist,b,id,chip,arrow:chip.firstChild})
 }
 if(r.jump)button($('#routes'),'地图跳转 · '+R[r.jump].name,()=>choose(r.jump)).className='jump';
 $('#routes').scrollLeft=0
}
function hotspots(){
 if(!pos)return;pointMap();
 let W=sphere.clientWidth,H=sphere.clientHeight,F=Math.max(W,.92*H)/(2*Math.tan(viewF*rad/2)),cp=Math.cos(lat*rad),sp=Math.sin(lat*rad);
 const cutX=W<500?40:58,top=H>410?104:76,limit=H-87;
 const placed=[];
 for(let target of hot){
  const {angle,b,dist,arrow}=target;
  let a=(angle-lon)*rad,dx=Math.sin(a),dz=Math.cos(a);
  // Use the projected doorway direction. Constrain close-range targets to the reachable floor band.
  let dy=-1.45/Math.max(dist,1.72),depth=dz*cp+dy*sp;
  let u=W/2+F*dx/depth,v=H/2-F*(dy*cp-dz*sp)/depth;
  target.chip.classList.toggle('active',Math.abs(a-Math.round(a/Math.PI/2)*Math.PI*2)<.47);arrow.style.display='inline-block';arrow.style.transform='rotate('+round(angle-lon)+'deg)';
  b.hidden=true;
  if(dz<.05||depth<.12||u<cutX*.6||u>W-cutX*.65||lat>29||lat< -74||v<top-28)continue;
  u=clamp(cutX,W-cutX,u);v=clamp(top,limit,v);
  if(u>W-84&&Math.abs(v-H/2)<85)u=Math.max(50,W-98);
  if(u<(W<800?145:198)&&v<(W<800?181:248))v=Math.min(limit,W<800?190:255);
  let row=0;
  while(placed.some(([px,py])=>Math.abs(px-u)<85&&Math.abs(py-v)<69)&&row++<3)v-=72;
  if(v<top || placed.some(([px,py])=>Math.abs(px-u)<80&&Math.abs(py-v)<63))continue;
  placed.push([u,v]);b.hidden=false;b.style.transform='translate3d('+round(u-43)+'px,'+round(v-46)+'px,0)'
 }
}
function setupPano(){
 const gl=sphere.getContext('webgl',{alpha:false,antialias:false,depth:false,powerPreference:'low-power'});
 if(!gl){ctx=sphere.getContext('2d',{alpha:false});return}
 const prog=gl.createProgram();
 function shader(type,src){let s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));gl.attachShader(prog,s)}
 shader(gl.VERTEX_SHADER,'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}');
 shader(gl.FRAGMENT_SHADER,`precision highp float;
 uniform sampler2D view;uniform vec2 size;uniform vec4 params;uniform vec2 texel;
 uniform float tone;uniform float inside;uniform float darkRoom;
 vec3 sampleView(vec2 p){return texture2D(view,vec2(fract(p.x),clamp(p.y,0.001,0.999))).rgb;}
 void main(){
  vec2 uv=gl_FragCoord.xy-size*.5;
  float Y=uv.y*params.y+params.z*params.w;
  float Z=params.z*params.y-uv.y*params.w;
  vec2 p=vec2(.5+params.x+atan(uv.x,Z)/6.2831853,.5-atan(Y,length(vec2(uv.x,Z)))/3.14159265);
  vec3 c=sampleView(p);
  if(tone>.5){
   // Local edge contrast with bounded gain to keep bright window frames free from ringing.
   vec3 avg=.25*(sampleView(p+texel.xy)+sampleView(p-texel.xy)+sampleView(p+vec2(texel.x,-texel.y))+sampleView(p+vec2(-texel.x,texel.y)));
   vec3 detail=clamp(c-avg,vec3(-.055),vec3(.055));
   float l=dot(c,vec3(.2126,.7152,.0722));
   c+=.54*detail;
   c*=mix(vec3(1.,1.004,1.01),vec3(.958,1.,1.042),inside);
   c=mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,mix(1.02,.90,inside));
   // Soft toe and shoulder, keeping actual shadows in low-light rooms.
   c+=.136*(c-.5)*(1.0-pow(abs(2.*clamp(l,0.,1.)-1.),2.));
   c-=.043*smoothstep(.59,1.,l);
   c+=darkRoom*.088*(1.-l)*smoothstep(0.,.24,l);
   vec2 q=uv/size;
   c*=(1.-.16*dot(q,q));c=.013+.984*c;
  }
  gl_FragColor=vec4(c,1.);
 }`);
 gl.linkProgram(prog);if(!gl.getProgramParameter(prog,gl.LINK_STATUS))throw Error('shader link');gl.useProgram(prog);
 gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
 let idx=gl.getAttribLocation(prog,'p');gl.enableVertexAttribArray(idx);gl.vertexAttribPointer(idx,2,gl.FLOAT,false,0,0);
 gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
 for(let k of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);
 for(let k of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,k,gl.LINEAR);
 const u={};for(let k of ['size','params','tone','inside','darkRoom','texel'])u[k]=gl.getUniformLocation(prog,k);
 paint=()=>{
  const w=sphere.width,h=sphere.height;gl.viewport(0,0,w,h);gl.uniform2f(u.size,w,h);
  gl.uniform4f(u.params,lon/360,Math.cos(lat*rad),Math.max(w,h*.92)/(2*Math.tan(viewF*rad/2)),Math.sin(lat*rad));
  gl.uniform2f(u.texel,.87/currentImage.width,.87/currentImage.height);
  gl.uniform1f(u.tone,look?1:0);gl.uniform1f(u.inside,['p1','garden','p4'].includes(pos)?0:1);gl.uniform1f(u.darkRoom,R[pos].f===-1||pos==='garage'?1:0);gl.drawArrays(gl.TRIANGLES,0,3)
 };
 gpu=gl
}
function refresh(){
 if(!panoData||pending)return;
 pending=true;
 requestAnimationFrame(()=>{pending=false;hotspots();if(gpu){paint();return}
 let {data,width:w,height:h}=panoData,src=new Uint32Array(data.buffer),W=sphere.width,H=sphere.height;
 if(!W||!H)return;
 let im=ctx.createImageData(W,H),buf=new Uint32Array(im.data.buffer),f=Math.max(W,H*.92)/(2*Math.tan(viewF*rad/2)),c=Math.cos(lat*rad),s=Math.sin(lat*rad),l=lon/360+.5;
 for(let j=0;j<H;j++){let y=H*.5-j,z=f*c-y*s,b=f*s+y*c;
 for(let i=0;i<W;i++){
  let x=i-W*.5,xx=(((Math.atan2(x,z)/(2*Math.PI)+l+2)%1)*w)|0,yy=((.5-Math.atan2(b,Math.sqrt(x*x+z*z))/Math.PI)*h)|0;
  buf[j*W+i]=src[Math.min(h-1,yy)*w+xx]
 }}
 sphere.style.filter=look?'contrast(1.075) saturate(.93) brightness(.98)':'none';ctx.putImageData(im,0,0)})
}
function fov(step){viewF=clamp(40,108,viewF+step);refresh()}
function fitPano(moving=false){
 let k=Math.min(devicePixelRatio,actualQuality==='high'?2:1.36,(moving&&!gpu?630:gpu?2048:1410)/Math.max(1,sphere.clientWidth,sphere.clientHeight));
 const w=Math.round(sphere.clientWidth*k),h=Math.round(sphere.clientHeight*k);
 if(w!==sphere.width||h!==sphere.height){sphere.width=w;sphere.height=h}refresh()
}
new ResizeObserver(()=>fitPano()).observe(sphere);

const isBase=id=>/^p[1-5]$/.test(id);
function urlFor(id,q){
 return q==='high'?'media/'+(isBase(id)?'':'tour/')+id+'.jpg':'media/tour/'+id+'.webp'
}
function imageFor(id,q){
 return new Promise((resolve,reject)=>{
  const img=new Image();img.decoding='async';img.onload=()=>resolve(img);img.onerror=reject;
  if(!fileMode){img.src=urlFor(id,q);return}
  const old=isBase(id),key=old?id.slice(1):id,dict=old?window.panos:window.tourBlobs;
  const open=()=>{img.src=dict[key];delete dict[key]};
  if(dict[key])open();else loadLib((old?'':'tour/')+id).then(open,reject)
 })
}
function dissolve(){
 if(!pos||reduced||!sphere.animate||!sphere.width||!sphere.height)return;
 let frame=document.createElement('canvas');frame.width=Math.min(1280,sphere.width);frame.height=Math.round(sphere.height*frame.width/sphere.width);
 if(gpu)paint();
 frame.getContext('2d').drawImage(sphere,0,0,frame.width,frame.height);
 frame.style.cssText='pointer-events:none;position:absolute;inset:0;width:100%;height:100%;filter:'+sphere.style.filter;
 sphere.after(frame);
 const transition=frame.animate([{opacity:1},{opacity:0}],{duration:330,easing:'cubic-bezier(.22,.7,.26,1)',fill:'both'});
 transition.onfinish=()=>frame.remove()
}
async function texture(img,q){
 let src=img;
 if(!gpu&&!ctx)setupPano();
 if(q==='high'&&gpu&&gpu.getParameter(gpu.MAX_TEXTURE_SIZE)<img.width)throw Error('texture size');
 if(fileMode&&q==='lite'){
  src=document.createElement('canvas');src.width=1536;src.height=768;src.getContext('2d').drawImage(img,0,0,1536,768)
 }
 if(gpu){
  gpu.texImage2D(gpu.TEXTURE_2D,0,gpu.RGBA,gpu.RGBA,gpu.UNSIGNED_BYTE,src);panoData=true
 }else{
  const c=document.createElement('canvas');c.width=src.width;c.height=src.height;const t=c.getContext('2d');t.drawImage(src,0,0);panoData=t.getImageData(0,0,c.width,c.height)
 }
 currentImage=src;
}
function resetView(){if(!pos)return;lon=R[pos].lon;lat=R[pos].lat;viewF=82;refresh()}
const first=new URLSearchParams(location.search).get('room');
function address(){
 if(location.protocol==='file:')return;
 try{let url=new URL(location.href);url.searchParams.set('room',pos);url.hash='visit';history.replaceState(null,'',url)}catch{}
}
function prefetch(id){
 if(fileMode||navigator.connection?.saveData||navigator.connection?.effectiveType==='2g')return;
 const list=hot.slice().sort((a,b)=>Math.cos((b.angle-lon)*rad)-Math.cos((a.angle-lon)*rad));
 let next=list.slice(0,mobile?1:2).map(r=>r.id);
 setTimeout(()=>{if(pos!==id||queued||!pano.getBoundingClientRect().height||pano.getBoundingClientRect().top>innerHeight)return;
  next.forEach(n=>{let i=new Image();i.fetchPriority='low';i.src=urlFor(n,quality)})},500)
}
async function choose(id,mode='travel'){
 if(!Object.prototype.hasOwnProperty.call(R,id))return;
 closeMap();const call=++serial;let prev=pos,same=prev===id,desired=quality;
 queued=id;$('#retry').hidden=true;
 if(mode==='travel'&&same&&actualQuality===quality){resetView();queued=null;$('#loading').hidden=true;return}
 $('#loading').textContent='载入'+R[id].name+'…';$('#loading').hidden=!!prev;
 const timer=setTimeout(()=>{if(call===serial&&queued)$('#loading').hidden=false},280);
 let fallback=false;
 try{
  let img;
  try{img=await imageFor(id,desired);if(call!==serial)return;if(!same)dissolve();await texture(img,desired)}
  catch(error){
   if(call!==serial||desired==='lite'&&fileMode)throw error;
   desired=desired==='high'?'lite':'high';img=await imageFor(id,desired);if(call!==serial)return;
   await texture(img,desired);fallback=true
  }
  if(call!==serial)return;
  if(mode==='travel'&&prev&&!same){historyVR.push({id:prev,lon,lat,viewF});if(historyVR.length>50)historyVR.shift()}
  pos=id;actualQuality=desired;queued=null;$('#loading').hidden=true;
  if(mode==='back'){
   let last=historyVR.pop();lon=last.lon;lat=last.lat;viewF=last.viewF
  }else if(!same){lon=R[id].lon;lat=R[id].lat;viewF=82}
  setTitle();connect();floorMap($('#mini'),R[id].f,false);
  if(mode!=='initial'&&mode!=='quality')address();
  fitPano();if(fallback){$('#resNote').textContent+=' · 已自动切换可用画质'}
  prefetch(id)
 }catch(e){
  if(call!==serial)return;queued=null;
  $('#loading').hidden=false;$('#loading').textContent='未能载入'+R[id].name;
  $('#retry').hidden=false;$('#retry').onclick=()=>choose(id,mode)
 }finally{clearTimeout(timer)}
}
$('#last').onclick=()=>{if(historyVR.length)choose(historyVR.at(-1).id,'back')};
$('#quality').value=quality;
$('#quality').onchange=e=>{quality=e.target.value;save('quality',quality);choose(queued||pos||'p1',queued&&queued!==pos?'travel':'quality')};
$('#look').onclick=()=>{look=!look;save('look',look?'real':'plain');if(pos)setTitle();refresh()};
$('#resetView').onclick=resetView;
sphere.addEventListener('webglcontextlost',e=>e.preventDefault());sphere.addEventListener('webglcontextrestored',()=>{gpu=null;if(pos)choose(pos,'restore')});
onApproach(pano,()=>{if(!serial)choose(Object.prototype.hasOwnProperty.call(R,first)?first:'p1','initial')});
let reTimer;
drag(sphere,(x,y)=>{
 let k=viewF/Math.max(sphere.clientWidth,sphere.clientHeight*.92);
 lon=(lon-x*k+360)%360;lat=clamp(-85,85,lat+y*k);
 if(!reTimer&&!gpu)fitPano(true);
 refresh();clearTimeout(reTimer);reTimer=setTimeout(()=>{reTimer=null;if(!gpu)fitPano()},140)
},v=>fov(-v*5));
sphere.onkeydown=e=>{if(!e.key.startsWith('Arrow'))return;e.preventDefault();lon=(lon+360+(e.key==='ArrowRight'?6:e.key==='ArrowLeft'?-6:0))%360;lat=clamp(-85,85,lat+(e.key==='ArrowUp'?5:e.key==='ArrowDown'?-5:0));refresh()};
const comparisons=['living','front','master','court','game','tea','roof','gym','collection','cinema','aerial'].map(key=>views.find(v=>v[0]===key));
function compare(i){
 mark('#compareNav',i);const id=comparisons[i][0];
 $('#cg').src='media/'+id+'.jpg';$('#real').src='media/real-'+id+'.webp';$('#realFile').href='media/real-'+id+'.png'
}
tabs('#compareNav',comparisons.map(c=>c[1]),compare);mark('#compareNav',0);
$('#reveal').oninput=e=>$('#comparePanel').style.setProperty('--split',e.target.value+'%');

