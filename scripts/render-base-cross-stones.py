#!/usr/bin/env python3
"""Material-specific CONCEPT visualizations of LITOS's generic crossed-base table.

These are stylized architectural renders, not photographs of actual slabs, orders,
stone samples or fabricated products. Keep the approved travertine PNG unchanged.
Only public, anonymous concept images are used. No network access or customer data.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import hashlib
import numpy as np
import sys

STONES = {
    'caliza': ((210,194,163),'limestone'),
    'macael': ((228,226,222),'macael'),
    'carrara': ((220,220,218),'carrara'),
    'marquina': ((31,35,38),'marquina'),
    'granito': ((133,131,129),'granite'),
    'cuarcita': ((167,168,162),'quartzite'),
    'calacatta': ((229,222,210),'calacatta'),
    'verde-alpi': ((24,72,60),'alpi'),
}
# Normalized masks over the square, previously approved LITOS concept image.
# Protect the vase and books, which are not part of the stone object.
SURFACES = (
    ((.111,.508),(.665,.489),(.686,.512),(.681,.537),(.391,.566),(.112,.531)),
    ((.250,.548),(.395,.567),(.394,.924),(.249,.951)),
    ((.395,.568),(.549,.543),(.549,.947),(.395,.922)),
)
OCCLUSIONS = (
    ((.197,.480),(.323,.478),(.336,.534),(.197,.532)),
    ((.348,.456),(.617,.457),(.612,.534),(.343,.542)),
)

def noise(rng,w,h,scale):
    small=rng.integers(0,255,(max(2,h//scale),max(2,w//scale)),dtype=np.uint8)
    expanded=Image.fromarray(small,'L').resize((w,h),Image.Resampling.BICUBIC)
    return (np.asarray(expanded,dtype=np.float32)-127.5)/127.5

def texture(stone,color,w,h,seed):
    rng=np.random.default_rng(seed)
    slow=noise(rng,w,h,240)
    mid=noise(rng,w,h,75)
    fine=noise(rng,w,h,12)
    grain=rng.standard_normal((h,w)).astype(np.float32)
    arr=np.broadcast_to(np.array(color,dtype=np.float32),(h,w,3)).copy()
    arr+=(slow*14+mid*6+fine*3+grain*1.6)[:,:,None]
    y,x=np.mgrid[0:h,0:w].astype(np.float32)
    if stone=='limestone':
        arr+=(rng.random((h,w))>.993)[:,:,None]*(-25)
    elif stone=='macael':
        z=x*.013+y*.021+slow*37+mid*9
        veins=np.exp(-(np.sin(z*.26)/.18)**2)*(.3+np.maximum(0,mid))
        arr-=veins[:,:,None]*14
    elif stone=='carrara':
        z=x*.013+y*.022+slow*43+mid*6
        veins=np.exp(-(np.sin(z*.30)/.17)**2)*(1+np.maximum(0,mid))
        arr-=veins[:,:,None]*42
        arr[:,:,2]+=2
    elif stone=='calacatta':
        z=x*.014-y*.017+slow*37+mid*9
        veins=np.exp(-(np.sin(z*.22)/.145)**2)*(1+np.maximum(0,mid))
        arr-=veins[:,:,None]*18
        gold=np.exp(-(np.sin(z*.22+.28)/.24)**2)*15
        arr[:,:,0]+=gold;arr[:,:,1]+=gold*.23;arr[:,:,2]-=gold*.30
    elif stone in ('marquina','alpi'):
        z=x*.019+y*.016+slow*44+mid*7
        veins=np.exp(-(np.sin(z*.32)/.10)**2)*(1+np.maximum(0,mid))
        if stone=='marquina':
            arr+=veins[:,:,None]*np.array([170,174,177])[None,None,:]
        else:
            arr+=veins[:,:,None]*np.array([167,160,119])[None,None,:]
            arr[:,:,1]+=slow*9
    elif stone=='quartzite':
        z=y*.055+x*.007+slow*20+mid*4
        bands=np.sin(z*1.1)*9+np.sin(z*2.6)*6
        arr+=bands[:,:,None]
    elif stone=='granite':
        specks=rng.normal(0,20,(h,w)).astype(np.float32)
        flecks=rng.random((h,w))
        specks=np.where(flecks>.975,specks+65,specks)
        specks=np.where(flecks<.04,specks-55,specks)
        arr+=specks[:,:,None]+fine[:,:,None]*9
    return np.uint8(np.clip(arr,0,255))

def build(source,output):
    image=Image.open(source).convert('RGB')
    w,h=image.size
    if w!=h or w<1024: raise ValueError('Approved concept must be square and >=1024 pixels')
    original=np.asarray(image,dtype=np.float32)
    lum=original[:,:,0]*.299+original[:,:,1]*.587+original[:,:,2]*.114
    light=np.clip((lum/177.)**.64,.52,1.28)[:,:,None]
    mask=Image.new('L',(w,h),0)
    draw=ImageDraw.Draw(mask)
    def points(poly):return [(round(x*w),round(y*h)) for x,y in poly]
    for poly in SURFACES:draw.polygon(points(poly),fill=255)
    for poly in OCCLUSIONS:draw.polygon(points(poly),fill=0)
    mask=mask.filter(ImageFilter.GaussianBlur(radius=max(1,w/600)))
    alpha=np.asarray(mask,dtype=np.float32)[:,:,None]/255
    output.mkdir(parents=True,exist_ok=True)
    for slug,(rgb,kind) in STONES.items():
        seed=int(hashlib.sha256(slug.encode()).hexdigest()[:8],16)
        generated=texture(kind,rgb,w,h,seed).astype(np.float32)
        colored=np.clip(generated*light+(original-lum[:,:,None])*.14,0,255)
        result=original*(1-alpha)+colored*alpha
        destination=output/('mesa-auxiliar-base-cruzada__'+slug+'.webp')
        Image.fromarray(np.uint8(np.clip(result,0,255)),'RGB').save(destination,format='WEBP',quality=87,method=5)
        print(destination.as_posix(),destination.stat().st_size,flush=True)

if __name__=='__main__':
    source=Path('assets/catalogo/conceptos/20261108/mesa-auxiliar-base-cruzada.png')
    target=Path(sys.argv[1] if len(sys.argv)>1 else '_site')/'assets/catalogo/conceptos/20261208'
    build(source,target)
