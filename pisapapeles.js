// Previsualización local. No se conserva el texto ni se envía el archivo.
(() => {
"use strict";
const paperSection=document.getElementById("pisapapeles");
if(!paperSection)return;
const $=s=>paperSection.querySelector(s);
const $$=s=>paperSection.querySelectorAll(s);
const scene=$("#design"),ctx=scene.getContext("2d");
const placeholder="Nombre Apellido Apellido";
const texturesReady=new Map();
let current="carrara",kind="name",paperView="examples",logo=null,fileToken=0;
const {materials, selector, mark, texture, priceByIndex, publishedPrice} = window.LitosPiedras;
// Una unidad con cantos pulidos y un nombre o un logotipo sencillo.
const byStone = new Map(materials.map(([id,label,index]) => [
  id, {label, price:priceByIndex(45,index,{increment:1})}
]));
$("#paper-stones").append(selector("Piedra del pisapapeles", id=>{
  material(id);
  updateDesign();
}));
function material(id){
  current=id;mark(paperSection,id);
  const {label,price}=byStone.get(id);
  $("#material").textContent=label;
  $("#paper-price").textContent=publishedPrice('pisapapeles__'+id) || price+' €';
  if(!texturesReady.has(id)){
    const tex=new Image();
    tex.onload=()=>{if(current===id) drawPaper()};
    tex.onerror=()=>{
      texturesReady.delete(id);
      if(current===id){
        show("dimensions");
        $("#paper-caption").textContent="No se ha podido cargar esta piedra. Vuelve a seleccionarla para reintentar.";
      }
    };
    tex.src=texture(id);
    texturesReady.set(id,tex);
  }
}
function show(id){
  paperView=id;
  $$(".views button").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.paperView===id)));
  $$(".landscape > *").forEach(el=>{el.toggleAttribute("hidden",el.id!==id)});
  $("#paper-caption").textContent=({
    examples:"Imagen conceptual de dos grabados en Verde Alpi y Carrara.",
    design:byStone.get(current).label+" · Simulación del grabado y la veta.",
    dimensions:"Medidas en centímetros. Cantos planos y esquinas a 90°."
  })[id];
  if(id==="design")drawPaper();
}
function updateDesign(){
  show("design");
}
function selectKind(k){
  kind=k;
  $$(".types button").forEach(b=>b.setAttribute("aria-pressed",String(b.dataset.kind===kind)));
  $("#personal-name").hidden=k!=="name";
  $("#personal-logo").hidden=k!=="logo";
  updateDesign();
}
$$("[data-kind]").forEach(b=>b.onclick=()=>selectKind(b.dataset.kind));
$$("[data-paper-view]").forEach(b=>b.onclick=()=>show(b.dataset.paperView));
$("#inscription").addEventListener("input",updateDesign);
$("#inscription").addEventListener("focus",()=>{updateDesign();if($("#inscription").value===placeholder)$("#inscription").select()});
function buffer(w,h){
  const c=document.createElement("canvas");c.width=w;c.height=h;return c;
}
// Tres caras de un prisma cuadrado, con proyección ortográfica y grosor de 1/5 de lado.
const S=840, H=.2*S, angle=17*Math.PI/180, tilt=43*Math.PI/180;
const u=[Math.cos(angle),-Math.sin(angle)*Math.sin(tilt)],v=[Math.sin(angle),Math.cos(angle)*Math.sin(tilt)],z=[0,Math.cos(tilt)];
const origin=[750-(u[0]+v[0])*S/2,485-((u[1]+v[1])*S+z[1]*H)/2];
function at(x,y,h){return [origin[0]+u[0]*x+v[0]*y,origin[1]+u[1]*x+v[1]*y+z[1]*h]}
function axes(o,a,b){ctx.setTransform(a[0],a[1],b[0],b[1],o[0],o[1])}
function polygon(c,pts){
  c.beginPath();c.moveTo(...pts[0]);pts.slice(1).forEach(p=>c.lineTo(...p));c.closePath();
}
let backdrop;
function table(){
  backdrop=buffer(1500,1000);
  const c=backdrop.getContext("2d");
  let seed=501;function rand(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296}
  const grad=c.createLinearGradient(0,0,1410,1120);
  grad.addColorStop(0,"#cbbfac");grad.addColorStop(.33,"#f8eee0");grad.addColorStop(.68,"#ede0cc");grad.addColorStop(1,"#c5b39a");
  c.fillStyle=grad;c.fillRect(0,0,1500,1000);
  for(let i=0;i<5;i++){
    c.save();c.shadowColor="#4a311e75";c.shadowBlur=6;c.shadowOffsetY=4;c.shadowOffsetX=4;
    c.translate(765,540);c.rotate(-.07-i*.026);
    c.fillStyle=grad;c.fillRect(-741+i*12,-710,1600-i*22,1280);
    c.restore();
  }
  const pixels=c.getImageData(0,0,1500,1000);
  for(let k=0;k<pixels.data.length;k+=4){
    let n=(rand()+rand()-1)*12;
    for(let i=0;i<3;i++)pixels.data[k+i]+=n;
  }
  c.putImageData(pixels,0,0);
  const shade=c.createLinearGradient(0,0,1450,900);
  [[0,.22],[.1,.04],[.18,.09],[.21,0],[.7,0],[.8,.115],[.81,.06],[.96,.14],[1,.23]].forEach(([off,a])=>shade.addColorStop(off,"rgba(71,45,19,"+a+")"));
  c.fillStyle=shade;c.fillRect(0,0,1500,1000);
}
function shadow(){
  const footprint=[at(0,0,H),at(S,0,H),at(S,S,H),at(0,S,H)];
  for(const [x,y,blur,opacity] of [[48,39,31,.29],[8,9,13,.44],[2,4,5,.44]]){
    ctx.save();ctx.shadowOffsetX=x;ctx.shadowOffsetY=y;ctx.shadowBlur=blur;
    ctx.shadowColor="rgba(57,36,23,"+opacity+")";ctx.fillStyle="#554737";
    polygon(ctx,footprint);ctx.fill();ctx.restore();
  }
}
function stoneFace(tex,face){
  ctx.save();
  const top=face==="top",front=face==="front";
  const height=top?S:H;
  axes(front?at(0,S,0):origin,front||top?u:v,top?v:z);
  if(top)ctx.drawImage(tex,45,4,204,204,0,0,S,S);
  else if(front)ctx.drawImage(tex,45,208,204,40.8,-.55,-.6,S+1.1,H+1);
  else {
    ctx.save();ctx.transform(0,-1,1,0,0,H);
    ctx.drawImage(tex,4.2,4,40.8,204,-.6,-.6,H+1,S+1.2);ctx.restore();
  }
  const light=ctx.createLinearGradient(0,0,S,top?S:0);
  if(top){
    light.addColorStop(0,"#fff4dd30");light.addColorStop(.32,"#fff8ea0d");light.addColorStop(.8,"#462e1b06");light.addColorStop(1,"#39251420");
  } else {
    light.addColorStop(0,front?"#26160465":"#472b1328");
    light.addColorStop(.36,front?"#2a170a80":"#4125094c");
    light.addColorStop(1,front?"#281d1399":"#f8ecd826");
  }
  ctx.fillStyle=light;ctx.fillRect(0,0,S,height);
  if(!top){
    ctx.fillStyle=front?"#170e0a12":"#ffefd50f";ctx.fillRect(0,0,S,H);
    const depth=ctx.createLinearGradient(0,0,0,H);
    depth.addColorStop(0,"#fff4e619");depth.addColorStop(.94,"#0806050c");depth.addColorStop(1,"#130e0635");
    ctx.fillStyle=depth;ctx.fillRect(0,0,S,H);
  }
  ctx.lineWidth=1.7;ctx.strokeStyle=top?"#fffae8a1":"#18100730";ctx.strokeRect(.75,.75,S-1.5,height-1.5);
  ctx.restore();
}
function nameLines(text){
  if(text===placeholder)return ["Nombre","Apellido Apellido"];
  const list=text.trim().split(/\s+/);
  if(text.length<14||list.length<2)return [text];
  let at=1;
  for(let i=2;i<list.length;i++){
    if(Math.abs(list.slice(0,i).join(" ").length-text.length/2)<Math.abs(list.slice(0,at).join(" ").length-text.length/2))at=i;
  }
  return [list.slice(0,at).join(" "),list.slice(at).join(" ")];
}
function markStone(){
  const dark=current==="verde-alpi"||current==="marquina";
  const text=$("#inscription").value.trim();
  const lines=nameLines(text);
  const art=buffer(S,S),c=art.getContext("2d");
  c.fillStyle=c.strokeStyle="#000";
  if(kind==="name"){
    c.textAlign="center";c.textBaseline="middle";
    const family=getComputedStyle(document.body).getPropertyValue("--serif");
    // Ajusta cada línea por separado con margen para tildes y descendentes.
    const sizes=lines.map((line,i)=>{
      const max=lines.length===1 ? 180 : i===0 ? 162 : 120;
      c.font=max+'px '+family;
      return Math.min(max,max*S*.85/Math.max(1,c.measureText(line).width));
    });
    const spacing=lines.length===1 ? 0 : (sizes[0]+sizes[1])*.64;
    lines.forEach((line,i)=>{
      c.font=sizes[i]+'px '+family;
      c.fillText(line,S/2,S/2+(i-.5)*spacing);
    });
  }else if(!logo){
    for(let r=128;r<=248;r+=60){
      c.beginPath();c.lineWidth=25;c.moveTo(S/2-r,S/2+263);c.lineTo(S/2-r,S/2-10);c.arc(S/2,S/2-10,r,Math.PI,2*Math.PI);c.lineTo(S/2+r,S/2+263);c.stroke();
    }
  }else{
    const factor=Math.min(655/logo.width,545/logo.height);
    c.drawImage(logo,(S-logo.width*factor)/2,(S-logo.height*factor)/2,logo.width*factor,logo.height*factor);
  }
  c.globalCompositeOperation="source-in";
  ctx.save();axes(origin,u,v);
  if(dark){ctx.shadowColor='rgba(12,9,4,.85)';ctx.shadowBlur=3;ctx.shadowOffsetX=1;ctx.shadowOffsetY=1}
  const layer=(paint,dx,dy)=>{c.fillStyle=paint;c.fillRect(0,0,S,S);ctx.drawImage(art,dx,dy)};
  layer("#261506",0,-2);layer("#fff0cf",0,2);
  const fill=c.createLinearGradient(0,260,250,560);
  [dark?"#b17f42":"#241508",dark?"#fff0bf":"#503421",dark?"#d7ad72":"#311d0d"].forEach((col,i)=>fill.addColorStop(i/2,col));
  layer(fill,0,0);ctx.restore();
  scene.setAttribute("aria-label","Pisapapeles de "+byStone.get(current).label+", 10 × 10 × 2 cm, "+(kind==="logo"?"con logotipo":text?"con el texto "+text:"sin texto"));
}
function drawPaper(){
  const tex=texturesReady.get(current);
  if(paperView!=="design")return;
  if(!tex?.naturalWidth){
    ctx.clearRect(0,0,scene.width,scene.height);
    return;
  }
  if(!backdrop)table();
  ctx.drawImage(backdrop,0,0);shadow();
  stoneFace(tex,"left");stoneFace(tex,"front");stoneFace(tex,"top");markStone();
}
// Solo se interpreta el archivo como imagen local. No se guarda ni se transmite.
const fileInput=$("#file-logo"),note=$("#file-note"),reset=$("#file-reset");
const defaultNote=note.textContent;
$("#file-open").onclick=()=>fileInput.click();
reset.onclick=()=>{
  fileToken++;logo=null;fileInput.value="";reset.hidden=true;note.textContent=defaultNote;
  $("#file-open").textContent="Elegir logotipo";updateDesign();
};
fileInput.addEventListener("change",async()=>{
  const file=fileInput.files[0];if(!file)return;
  fileInput.value="";const token=++fileToken;
  if(!["image/png","image/webp","image/jpeg"].includes(file.type)||file.size>8*1024*1024){note.textContent="Elige un PNG, JPG o WebP de hasta 8 MB.";return}
  const url=URL.createObjectURL(file);
  try{
    const bitmap=new Image();bitmap.src=url;await bitmap.decode();
    if(token!==fileToken)return;
    const k=Math.min(1,900/Math.max(bitmap.naturalWidth,bitmap.naturalHeight));
    const out=buffer(Math.max(1,Math.round(bitmap.naturalWidth*k)),Math.max(1,Math.round(bitmap.naturalHeight*k)));
    const c=out.getContext("2d");c.drawImage(bitmap,0,0,out.width,out.height);
    const data=c.getImageData(0,0,out.width,out.height),d=data.data;
    const luminance=i=>.2126*d[i]+.7152*d[i+1]+.0722*d[i+2];
    let alpha=false;
    for(let i=3;i<d.length;i+=4)if(d[i]<30){alpha=true;break}
    const bg=[0,(out.width-1)*4,(out.height-1)*out.width*4,d.length-4].reduce((v,i)=>v+luminance(i),0)/4;
    let visible=0;
    for(let i=0;i<d.length;i+=4){
      if(!alpha)d[i+3]=Math.min(255,Math.max(0,Math.abs(luminance(i)-bg)-12)*2);
      if(d[i+3]>35)visible++;
    }
    if(!visible)throw Error("empty");
    c.putImageData(data,0,0);logo=out;reset.hidden=false;
    $("#file-open").textContent="Cambiar logotipo";
    note.textContent="Simulación a una tinta. El archivo permanece en tu dispositivo.";
    if(kind==="logo")updateDesign();
  }catch{if(token===fileToken)note.textContent="No se distingue el logotipo. Prueba con un PNG con fondo transparente."}
  finally{URL.revokeObjectURL(url)}
});
material("carrara");
show("examples");
for(const el of $$(".landscape,.views,.choose,.marking,.paper-caption")) el.hidden=false;
})();
