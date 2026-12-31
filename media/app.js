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
