/* Entirely local PNG export. No request, file upload or personal text in filenames. */
(() => {
  'use strict';
  const imageFrom=source=>new Promise((resolve,reject)=>{const image=new Image();image.onload=()=>resolve(image);image.onerror=()=>reject(Error('No se pudo rasterizar la composición.'));image.src=source;});
  async function download(scene){
    await document.fonts.ready;
    const clone=scene.svg.cloneNode(true);
    // Canvas uses the same already-loaded FontFace as live SVG, avoiding SVG-as-image font fallback.
    clone.querySelector('[data-layer="text"]').remove();
    clone.querySelector('[data-layer="guides"]')?.remove();
    const xml=new XMLSerializer().serializeToString(clone);
    const source=URL.createObjectURL(new Blob([xml],{type:'image/svg+xml;charset=utf-8'}));
    let image;
    try{image=await imageFrom(source);}finally{URL.revokeObjectURL(source);}
    const canvas=document.createElement('canvas');canvas.width=2000;canvas.height=2000;
    const ctx=canvas.getContext('2d');
    if(!ctx)throw Error('Tu navegador no permite exportar la imagen.');
    ctx.scale(2,2);ctx.drawImage(image,0,0,1000,1000);
    ctx.textBaseline='alphabetic';
    for(const run of scene.runs){
      ctx.font=run.font;ctx.textAlign=run.align;
      ctx.fillStyle=scene.finish.shadow;
      ctx.fillText(run.text,run.x-.45,run.y-.55);
      ctx.fillStyle=scene.finish.light;ctx.globalAlpha=.45;
      ctx.fillText(run.text,run.x+.3,run.y+.65);
      ctx.globalAlpha=1;ctx.fillStyle=run.color;
      ctx.fillText(run.text,run.x,run.y);
    }
    const blob=await new Promise(resolve=>canvas.toBlob(resolve,'image/png'));
    if(!blob)throw Error('La exportación no está disponible. Inténtalo de nuevo.');
    const url=URL.createObjectURL(blob),a=document.createElement('a');
    a.href=url;a.download='LITOS-simulacion-orientativa.png';document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),30000);
    return blob;
  }
  const SVG='http://www.w3.org/2000/svg';
  function add(parent,tag,attributes={},content){
    const element=document.createElementNS(SVG,tag);
    for(const [name,value] of Object.entries(attributes))element.setAttribute(name,String(value));
    if(content!==undefined)element.textContent=content;
    parent.append(element);return element;
  }
  // Redondear los extremos y restarlos evita sumar dos redondeos independientes.
  function placement(box,f,width,height){
    const x0=Math.round((box.x-f.x)*10*width/f.w),x1=Math.round((box.x+box.w-f.x)*10*width/f.w);
    const y0=Math.round((box.y-f.y)*10*height/f.h),y1=Math.round((box.y+box.h-f.y)*10*height/f.h);
    const external=box.kind.startsWith('accessory');
    if(![x0,x1,y0,y1].every(Number.isFinite)||x0>=x1||y0>=y1||y0<0||y1>height*10||
       (!external&&(x0<0||x1>width*10))||x1<=0||x0>=width*10){
      throw Error('Hay un elemento fuera de la cara visible. Revisa su posición y tamaño.');
    }
    return {x:x0/10,y:y0/10,w:(x1-x0)/10,h:(y1-y0)/10,right:(10*width-x1)/10,bottom:(10*height-y1)/10};
  }
  function makePlan(scene,width,height){
    if(!Number.isInteger(width)||!Number.isInteger(height)||width<50||height<50||width>3000||height>3000)throw Error('Introduce ancho y alto reales entre 50 y 3000 mm.');
    if(scene.truncated||scene.unrendered)throw Error('Corrige los elementos incompletos antes de generar el plano.');
    const f=scene.face, rows=scene.boxes.length+scene.inscription.length;
    const positions=scene.boxes.map(b=>placement(b,f,width,height));
    const minX=Math.min(0,...positions.map(b=>b.x));
    const maxX=Math.max(width,...positions.map(b=>b.x+b.w));
    const ox=58-minX,oy=62;
    const pageWidth=Math.max(maxX-minX+110,480-minX),pageHeight=height+142+rows*8;
    const svg=add(document.createDocumentFragment(),'svg',{xmlns:SVG,width:pageWidth+'mm',height:pageHeight+'mm',viewBox:`0 0 ${pageWidth} ${pageHeight}`,'data-units':'mm',role:'img'});
    add(svg,'title',{},'LITOS · Plano de colocación');
    add(svg,'desc',{},'Cotas en milímetros sobre la cara vista indicada.');
    add(svg,'desc',{},scene.inscription.map(field=>field.label+': '+field.text).join(' | '));
    add(svg,'rect',{width:pageWidth,height:pageHeight,fill:'#fffdf9'});
    add(svg,'text',{x:ox,y:17,'font-family':'Arial, sans-serif','font-size':7,fill:'#282723','font-weight':'bold'},'LITOS · PLANO DE COLOCACIÓN');
    add(svg,'text',{x:ox,y:26,'font-family':'Arial, sans-serif','font-size':4,fill:'#59544d'},`${scene.model.name} · ${scene.material.name} · ${scene.layout.name}`);
    const drawing=add(svg,'g',{id:'CARA_VISTA',fill:'none',stroke:'#2f3131','stroke-width':'.6'});
    add(drawing,'rect',{x:ox,y:oy,width,height});
    const dimensions=add(svg,'g',{id:'COTAS',fill:'none',stroke:'#6c6258','stroke-width':'.35'});
    add(dimensions,'path',{d:`M${ox} ${oy-9}H${ox+width}M${ox} ${oy-12}V${oy-6}M${ox+width} ${oy-12}V${oy-6}M${ox-9} ${oy}V${oy+height}M${ox-12} ${oy}H${ox-6}M${ox-12} ${oy+height}H${ox-6}`});
    add(svg,'text',{x:ox+width/2,y:oy-12,'text-anchor':'middle','font-family':'Arial, sans-serif','font-size':5,fill:'#453d36'},width+' mm');
    add(svg,'text',{x:ox-15,y:oy+height/2,transform:`rotate(-90 ${ox-15} ${oy+height/2})`,'text-anchor':'middle','font-family':'Arial, sans-serif','font-size':5,fill:'#453d36'},height+' mm');
    const fmt=value=>Number(value.toFixed(1));
    if(minX<0||maxX>width){
      add(svg,'text',{x:ox,y:34,'font-family':'Arial, sans-serif','font-size':4,fill:'#76572f'},
        'Con complementos · ancho '+fmt(-minX)+' + '+width+' + '+fmt(maxX-width)+' = '+fmt(maxX-minX)+' mm');
    }
    const names={symbol:'Cruz',devotional:'Imagen',ornament:'Motivo',secondary:'Adicional',separator:'Separador',secondSeparator:'Separador 2',frame:'Marco',accessory:'Complemento 1',accessory2:'Complemento 2'};
    const catalog=window.LitosMemorialData.catalog;
    const labels=[];
    scene.boxes.forEach((box,index)=>{
      const p=positions[index],kind=box.kind;
      const item=box.id?(kind.startsWith('accessory')?catalog.accessories:catalog.ornaments).find(entry=>entry.id===box.id):null;
      const inscription=kind.startsWith('text:')?scene.inscription.find(field=>'text:'+field.id===kind):null;
      const label=inscription?'Texto · '+inscription.label:(names[kind]||kind)+(item?' · '+item.name:'');
      const color=kind.startsWith('text:')?'#536784':kind==='frame'?'#8a7561':'#986749';
      const group=add(svg,'g',{id:'ELEMENTO_'+(index+1),fill:'none',stroke:color,'stroke-width':'.45'});
      add(group,'rect',{x:fmt(ox+p.x),y:fmt(oy+p.y),width:fmt(p.w),height:fmt(p.h)});
      add(svg,'text',{x:fmt(ox+p.x+2),y:fmt(oy+p.y+Math.min(6,p.h/2)),'font-family':'Arial, sans-serif','font-size':4,fill:color},String(index+1));
      labels.push(`${index+1}. ${label}   X ${fmt(p.x)} · Y ${fmt(p.y)} · ${fmt(p.w)} × ${fmt(p.h)} mm`);
    });
    let y=oy+height+13;
    add(svg,'text',{x:ox,y,'font-family':'Arial, sans-serif','font-size':5,'font-weight':'bold',fill:'#282723'},'ELEMENTOS · ORIGEN EN ESQUINA SUPERIOR IZQUIERDA');
    for(const line of labels){y+=8;add(svg,'text',{x:ox,y,'font-family':'Arial, sans-serif','font-size':4.3,fill:'#393630'},line);}
    for(const field of scene.inscription){y+=8;add(svg,'text',{x:ox,y,'font-family':'Arial, sans-serif','font-size':4.3,fill:'#393630'},field.label+': '+field.text.replace(/\s+/gu,' ').slice(0,95));}
    y+=9;add(svg,'text',{x:ox,y,'font-family':'Arial, sans-serif','font-size':4.3,fill:'#393630'},'Letra: '+scene.font.name+' (aproximación) · Color común: '+scene.finish.id);
    if(scene.warnings.length){y+=8;add(svg,'text',{x:ox,y,'font-family':'Arial, sans-serif','font-size':4.3,fill:'#9a352b'},scene.warnings.join(' ').slice(0,120));}
    return svg;
  }
  function downloadPlan(scene,width,height){
    const svg=makePlan(scene,width,height);
    const blob=new Blob([new XMLSerializer().serializeToString(svg)],{type:'image/svg+xml;charset=utf-8'});
    const url=URL.createObjectURL(blob),a=document.createElement('a');
    a.href=url;a.download='LITOS-plano-colocacion-orientativo.svg';document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),30000);
    return blob;
  }
  window.LitosMemorialExport={download,makePlan,downloadPlan,placement};
})();
