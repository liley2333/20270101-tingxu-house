'use strict';
const $=s=>document.querySelector(s), clamp=(a,b,x)=>Math.max(a,Math.min(b,x));
function tabs(sel,names,fn){
 let list=$(sel);names.forEach((n,i)=>{let b=document.createElement('button');b.innerHTML=n;b.onclick=()=>fn(i);list.append(b)})
}
function mark(sel,i){[...$(sel).children].forEach((b,j)=>{b.classList.toggle('on',i===j);b.setAttribute('aria-pressed',i===j)})}
let g=0, drawing=0,ratio=1;
const views=[
['front','南立面','石色横檐和木格栅把三个楼层连成一体。车库居西，深色窄边窗朝向东侧庭院。'],
['aerial','鸟瞰','宅基地南侧留出 6.5 米进深，两侧接后院。屋顶层向北退进，给躺椅和绿植留出空间。'],
['court','水庭','坐在水边回望客厅。取水台和工具柜靠东，菜畦与花圃沿南墙排开。'],
['living','会客厅','落地窗外是庭院，窗内用暖木和亚麻色软装衔接。沙发朝向悬浮电视柜，通往内厅的过道留在北侧。'],
['tea','茶室','四人小桌临东窗，两面玻璃移门分别连接会客厅和内厅。'],
['master','主卧','木饰面床头墙背后是一段短廊，把更衣与洗漱动线收在床后。向南和向东的窗引入两面自然光。'],
['game','电竞房','书桌嵌入楼梯西侧的凹位，暖木格栅配合层板灯。电竞房和洗衣区分别从梯厅进入。'],
['gym','健身房','玻璃移门连接露台。跑步机靠东，活动垫与小器械放在中间，向西留出通往收藏室的路线。'],
['collection','收藏室','两侧陈列架与中央展台形成回游动线。展品为尺度示意，封闭柜、控湿和灯光需根据藏品材质选择。'],
['cinema','影音室','地下室东北角安排独立影音室。木条、柔光和织物围合出观影区，设备间位于另一侧。'],
['roof','露台','午后可以在木平台上晒太阳。两端的绿植围合出休息区，中间留作活动和晾晒。']];
function gallery(i,open=false){
 g=(i+views.length)%views.length;let [file,name,copy]=views[g];mark('#galleryNav',g);
 $('#galleryImg').src='media/'+file+'.webp';$('#galleryImg').alt=name;$('#indexN').textContent=String(g+1).padStart(2,'0')+'    /    '+views.length;$('#galleryTitle').textContent=name;$('#galleryText').textContent=copy;
 if(open)openImage('media/'+file+'.jpg',name)
}
tabs('#galleryNav',views.map(v=>v[1]),gallery);gallery(2);$('#openGallery').onclick=()=>gallery(g,true);
let plans=['总平面','南庭院放大','地下层','一层','二层','三层与露台','立面与剖面','给排水示意'];
function plan(i){drawing=i;$('#cadOpen').href="cad.html#"+(i+1);mark('#drawingNav',i);$('#drawing').src='drawings/A-'+(i+1)+'.png';$('#drawing').alt=plans[i]}
tabs('#drawingNav',plans.map((n,i)=>'<i>A–0'+(i+1)+'</i>'+n),plan);plan(0);$('#openPlan').onclick=()=>openImage($('#drawing').src,plans[drawing]);
function openImage(src,t){$('#lightTitle').textContent=t;let el=$('#zoomImg');el.onload=()=>magnify(0);el.src=src;el.alt=t;$('#light').showModal();if(el.complete)magnify(0)}
function magnify(k){let el=$('#zoomImg'),p=$('#large');if(!el.naturalWidth)return;let a=(p.scrollLeft+p.clientWidth/2)/Math.max(p.scrollWidth,1),b=(p.scrollTop+p.clientHeight/2)/Math.max(p.scrollHeight,1);ratio=k?clamp(1,8,ratio*k):1;let scale=Math.min(p.clientWidth/el.naturalWidth,p.clientHeight/el.naturalHeight)*ratio;el.style.width=el.naturalWidth*scale+'px';el.style.height=el.naturalHeight*scale+'px';p.scrollLeft=a*p.scrollWidth-p.clientWidth/2;p.scrollTop=b*p.scrollHeight-p.clientHeight/2}
$('#large').onwheel=e=>{if(e.ctrlKey){e.preventDefault();magnify(e.deltaY<0?1.12:.89)}};
window.addEventListener('resize',()=>{if($('#light').open)magnify(0)});
async function fullscreen(id){try{if(document.fullscreenElement)await document.exitFullscreen();else await $('#'+id).requestFullscreen()}catch{let el=$('#'+id);el.classList.toggle('expand')}}
function drag(canvas,onmove,onzoom){
 const pointers=new Map();function info(){
  const [a,b]=pointers.values();return b?[0,0,Math.hypot(a[0]-b[0],a[1]-b[1])]:[...a,0]
 }
 canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,[e.clientX,e.clientY])};
 canvas.onpointermove=e=>{if(!pointers.has(e.pointerId))return;const a=info();pointers.set(e.pointerId,[e.clientX,e.clientY]);const b=info();
 if(a[2]>1&&b[2]>1)onzoom(clamp(-2,2,Math.log(b[2]/a[2])*8));else if(pointers.size===1)onmove(b[0]-a[0],b[1]-a[1])};
 canvas.onlostpointercapture=canvas.onpointerup=canvas.onpointercancel=e=>pointers.delete(e.pointerId);
 canvas.onwheel=e=>{e.preventDefault();onzoom(clamp(-2,2,-e.deltaY/100))}
}
function loadLib(file){return new Promise((resolve,reject)=>{const s=document.createElement('script');s.src='media/'+file+'.js';s.onload=resolve;s.onerror=reject;document.head.append(s)})}
function onApproach(el,fn){if(!window.IntersectionObserver)return fn();const io=new IntersectionObserver(list=>{if(list[0].isIntersecting){io.disconnect();fn()}},{rootMargin:'480px'});io.observe(el)}
const mobile=matchMedia('(pointer:coarse)').matches||innerWidth<760;
const floors=[
 ['完整建筑','首层与车行入口相接，三层退进 4.6 米。模型为体量示意，庭院植被经过简化。'],
 ['地下层　·　150 ㎡','设备间、储藏、手作区与家庭影音室。地下层的通风、采光与疏散须专项设计。'],
 ['一层　·　150 ㎡','车库、玄关、会客厅、独立茶室、餐厨区和北向工作室。客卫靠近工作室。'],
 ['二层　·　150 ㎡','两间次卧、一间带衣帽间和主卫的套房，楼梯两侧分别安排书廊与家庭厅。'],
 ['三层　·　92.5 ㎡','电竞室、健身房、收藏室、洗衣区与卫生间围绕梯厅分布。南边另有 57.5 ㎡ 露台。']];
let activeFloor=-2,az=.48,el=.42,zoo=1,model,ren,cam,T=null,drawModel=()=>{};
function zoomM(k){zoo=clamp(.55,3,zoo*k);drawModel()}
function setFloor(i){
 activeFloor=i;let j=i+2;mark('#modelNav',j);$('#floorTitle').textContent=floors[j][0];$('#floorText').textContent=floors[j][1];$('#iso').hidden=i===-2;
 az=i===-2?.46:.23;el=i===-2?.41:1.12;zoo=1;
 if(model){ren.shadowMap.needsUpdate=true;model.children.forEach(o=>{if(o.userData.lev!=null)o.visible=i===-2?o.userData.lev!==-1:o.userData.lev===i});drawModel()}
 else {$('#modelArea').innerHTML='<img src="media/'+(i===-2?'aerial.jpg':'ax'+(i+1)+'.png')+'" alt="建筑示意图">';$('#stageLabel').textContent='此设备使用静态轴测图';document.querySelectorAll('#stage .control button').forEach((v,i)=>v.hidden=i<3)}
}
tabs('#modelNav',['全景模型','地下层','一层','二层','三层'],i=>setFloor(i-2));
function setupModel(){
 const target=$('#modelArea');ren=new T.WebGLRenderer({antialias:true,alpha:true,powerPreference:"low-power"});target.append(ren.domElement);
 ren.setPixelRatio(Math.min(mobile?1.5:1.58,window.devicePixelRatio));ren.shadowMap.enabled=!mobile;ren.shadowMap.autoUpdate=false;ren.shadowMap.type=T.PCFSoftShadowMap;
 model=new T.Scene();cam=new T.OrthographicCamera(-1,1,1,-1,.1,170);
 const hemi=new T.HemisphereLight(0xfff7e9,0xd7d8d9,1.87),sun=new T.DirectionalLight(0xfff7e8,2.14);
 sun.position.set(-8,21,11);sun.castShadow=true;sun.shadow.mapSize.set(1024,1024);Object.assign(sun.shadow.camera,{left:-18,right:18,bottom:-18,top:18,near:.5,far:60});sun.shadow.normalBias=.024;model.add(sun,hemi);
 const geos={box:new T.BoxGeometry(),cyl:new T.CylinderGeometry(.5,.5,1,mobile?10:18),ball:new T.SphereGeometry(.5,mobile?8:14,mobile?6:9)};
 let groups={};
 for(let p of PARTS){let [n,m,s,x,y,z,w,d,h]=p;if(n===8&&d>21)continue;let key=n+'_'+s+'_'+(m==='glass');(groups[key]??=[]).push(p)}
 for(let group of Object.values(groups)){
 let [n,m,s]=group[0],gl=m==='glass';
 let ob=new T.InstancedMesh(geos[s],new T.MeshStandardMaterial({roughness:.74,transparent:gl,opacity:gl?.19:1,depthWrite:!gl}),group.length);
 ob.userData.lev=n;ob.castShadow=!gl;ob.receiveShadow=!gl;
 group.forEach(([n,m,s,x,y,z,w,d,h],i)=>{let mat=new T.Matrix4().makeScale(w,h,d);mat.setPosition(x-6.25,z+h*.5,6-y);ob.setMatrixAt(i,mat);ob.setColorAt(i,new T.Color('#'+PALETTE[m]))});model.add(ob)}
 let waiting=false;drawModel=()=>{if(waiting)return;waiting=true;requestAnimationFrame(()=>{waiting=false;
  let W=target.clientWidth,H=target.clientHeight,ar=W/H,i=activeFloor;
  if(!H)return;let r=(i===-2?Math.max(14,15/ar):Math.max(9.5,10.1/ar))/zoo;
  Object.assign(cam,{left:-r*ar,right:r*ar,bottom:-r,top:r});cam.updateProjectionMatrix();
  let c=new T.Vector3(0,i===-2?3.34:[-2.51,1.03,4.65,7.73][i+1],i===-2?2.3:0);
  cam.position.set(55*Math.sin(az)*Math.cos(el),55*Math.sin(el),55*Math.cos(az)*Math.cos(el)).add(c);cam.lookAt(c);ren.render(model,cam)})
 };
 new ResizeObserver(()=>{ren.setSize(target.clientWidth,target.clientHeight);drawModel()}).observe(target);
 drag(ren.domElement,(x,y)=>{az-=x*.009;el=clamp(.03,1.568,el+y*.007);drawModel()},v=>zoomM(Math.exp(.125*v)))
}
onApproach($('#stage'),async()=>{
 $('#stageLabel').textContent='正在载入模型…';
 try{await Promise.all([loadLib('three.min'),loadLib('scene')]);T=window.THREE;$('#modelArea').replaceChildren();setupModel();
 $('#stageLabel').textContent='拖动旋转 · 双指或滚轮缩放';
 document.querySelectorAll('#stage .control button').forEach(b=>b.hidden=false);
 ren.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();model=null;setFloor(activeFloor)})}
 catch(e){model=null;console.warn('静态分层视图',e)}
 setFloor(activeFloor)
});
const spots=[['南庭院',1,14,14],['会客厅',2,140,-7],['餐厅',5,14,-4],['主卧',3,38,-6],['露台',4,-27,-3]];
window.panos={};let pos=0,lon=0,lat=0,viewF=83,panoData=null,pending=false;
const sphere=$('#sphere'),rad=Math.PI/180;
let gpu=null,ctx=null,paint=null;
function setupPano(){
 try{
  const gl=sphere.getContext('webgl',{alpha:false,antialias:false,depth:false,powerPreference:'low-power'});if(!gl)throw Error('canvas');
  const prog=gl.createProgram();
  function shader(type,src){let s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));gl.attachShader(prog,s)}
  shader(gl.VERTEX_SHADER,'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}');
  shader(gl.FRAGMENT_SHADER,`precision highp float;
   uniform sampler2D view;uniform vec2 size;uniform vec4 params;
   void main(){
    vec2 uv=gl_FragCoord.xy-size*.5;
    float Y=uv.y*params.y+params.z*params.w;
    float Z=params.z*params.y-uv.y*params.w;
    float u=fract(.5+params.x+atan(uv.x,Z)/6.2831853);
    float v=.5-atan(Y,length(vec2(uv.x,Z)))/3.14159265;
    gl_FragColor=texture2D(view,vec2(u,v));
   }`);
  gl.linkProgram(prog);if(!gl.getProgramParameter(prog,gl.LINK_STATUS))throw Error('link');gl.useProgram(prog);
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
  const index=gl.getAttribLocation(prog,'p');gl.enableVertexAttribArray(index);gl.vertexAttribPointer(index,2,gl.FLOAT,false,0,0);
  const tex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex);for(let k of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T])gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE);
  for(let k of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER])gl.texParameteri(gl.TEXTURE_2D,k,gl.LINEAR);
  const size=gl.getUniformLocation(prog,'size'),par=gl.getUniformLocation(prog,'params');
  paint=()=>{const w=sphere.width,h=sphere.height;gl.viewport(0,0,w,h);gl.uniform2f(size,w,h);gl.uniform4f(par,lon/360,Math.cos(lat*rad),Math.max(w,h*.92)/(2*Math.tan(viewF*rad/2)),Math.sin(lat*rad));gl.drawArrays(gl.TRIANGLES,0,3)};
  gpu=gl
 }catch(e){ctx=sphere.getContext('2d',{alpha:false})}
}
sphere.addEventListener('webglcontextlost',e=>e.preventDefault());sphere.addEventListener('webglcontextrestored',()=>{gpu=null;choose(pos)});

function refresh(){
 if(pending||!panoData)return;pending=true;
 requestAnimationFrame(()=>{pending=false;if(gpu){paint();return}let {data,width:w,height:h}=panoData,src=new Uint32Array(data.buffer),W=sphere.width,H=sphere.height;
 let im=ctx.createImageData(W,H),buf=new Uint32Array(im.data.buffer),f=Math.max(W,H*.92)/(2*Math.tan(viewF*rad/2)),c=Math.cos(lat*rad),s=Math.sin(lat*rad),l=lon/360+.5;
 for(let j=0;j<H;j++){
  let y=H*.5-j,z=f*c-y*s,b=f*s+y*c;
  for(let i=0;i<W;i++){
   let x=i-W*.5,xx=(((Math.atan2(x,z)/(2*Math.PI)+l+2)%1)*w)|0,yy=((.5-Math.atan2(b,Math.sqrt(x*x+z*z))/Math.PI)*h)|0;
   buf[j*W+i]=src[Math.min(h-1,yy)*w+xx]
  }
 }ctx.putImageData(im,0,0)})
}

function fov(step){viewF=clamp(38,108,viewF+step);refresh()}
function fitPano(moving=false){
 let k=Math.min(devicePixelRatio,mobile?1.6:1.5,(moving&&!gpu?620:gpu?1950:1350)/Math.max(1,sphere.clientWidth,sphere.clientHeight));
 const w=Math.round(sphere.clientWidth*k),h=Math.round(sphere.clientHeight*k);if(w!==sphere.width||h!==sphere.height){sphere.width=w;sphere.height=h}refresh()
}
new ResizeObserver(()=>fitPano()).observe(sphere);
let serial=0;
function choose(i){
 let call=++serial;pos=i;mark('#panoNav',i);
 let [name,id,a,b]=spots[i];$('#loading').hidden=false;$('#loading').textContent='载入'+name;$('#nextPoint').textContent='前往'+spots[(i+1)%spots.length][0]+'　→';
 function fail(){if(call===serial)$('#loading').textContent='载入失败，点击场景名重试'}
 function load(src){
  if(call!==serial)return;let img=new Image();img.onload=()=>{if(call!==serial)return;
  if(!gpu&&!ctx)setupPano();
  if(gpu){
   if(img.width>gpu.getParameter(gpu.MAX_TEXTURE_SIZE)){load('media/p'+id+'.webp');return}
   gpu.texImage2D(gpu.TEXTURE_2D,0,gpu.RGBA,gpu.RGBA,gpu.UNSIGNED_BYTE,img);panoData=true
  }else{let tmp=document.createElement('canvas');tmp.width=img.width;tmp.height=img.height;tmp.getContext('2d').drawImage(img,0,0);panoData=tmp.getContext('2d').getImageData(0,0,img.width,img.height)}
  lon=a;lat=b;viewF=83;fitPano();$('#loading').hidden=true};
  img.onerror=()=>src.endsWith('.webp')?load('media/p'+id+'.jpg'):fail();img.src=src
 }
 if(location.protocol==='file:'){
  let open=()=>load(window.panos[id]);if(window.panos[id])open();else loadLib('p'+id).then(open).catch(fail)
 }else load('media/p'+id+(mobile?'.webp':'.jpg'))
}
tabs('#panoNav',spots.map(p=>p[0]),choose);onApproach($('#pano'),()=>{if(!serial)choose(0)});
let reTimer;
drag(sphere,(x,y)=>{lon=(lon-x*viewF/Math.max(sphere.clientWidth,sphere.clientHeight*.92)+360)%360;lat=clamp(-80,80,lat+y*viewF/Math.max(sphere.clientWidth,sphere.clientHeight*.92));if(!reTimer)fitPano(true);refresh();clearTimeout(reTimer);reTimer=setTimeout(()=>{reTimer=null;fitPano()},130)},v=>fov(-v*5));
sphere.onkeydown=e=>{if(!e.key.startsWith('Arrow'))return;e.preventDefault();lon=(lon+360+(e.key==='ArrowRight'?6:e.key==='ArrowLeft'?-6:0))%360;lat=clamp(-80,80,lat+(e.key==='ArrowUp'?5:e.key==='ArrowDown'?-5:0));refresh()};

