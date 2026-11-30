# Packs anim-assets/<sys> (Blender turn renders) into assets/carts/<sys>/insert/ for Slot.
import sys,os,json,io
import numpy as np,png
from PIL import Image
REPO=os.path.expanduser(os.environ['SLOT_REPO']+'/assets/carts')
FLIP={'pce','intv','psp','vectrex'}
def rd16(p):
    r=png.Reader(filename=p);w,h,rows,info=r.asRGBA()
    a=np.vstack([np.asarray(row,dtype=np.uint16) for row in rows]).reshape(h,w,4)
    if info['bitdepth']==8:a=a*257
    return a
def rgba8(p):return np.asarray(Image.open(p).convert('RGBA'))
def wr16(p,a):
    h,w,_=a.shape;png.Writer(w,h,greyscale=False,alpha=True,bitdepth=16,compression=9).write(open(p,'wb'),a.reshape(h,w*4).tolist())
FIT=(1.0,1.0)  # set per system in pack(): resample every frame so frame 0 matches shell.png exactly
def _rs(a,mode):
    # scale the canvas content about its centre by 1/FIT (exact, sub-pixel), same canvas size
    if FIT==(1.0,1.0):return a
    h,w=a.shape[:2];cx,cy=w/2,h/2;sx,sy=FIT
    aff=(sx,0,cx-sx*cx,0,sy,cy-sy*cy)
    if a.dtype==np.uint16:
        ch=[np.asarray(Image.fromarray(a[...,k].astype(np.float32),'F').transform((w,h),Image.AFFINE,aff,Image.NEAREST if k<2 else Image.BILINEAR)) for k in range(4)]
        return np.clip(np.stack(ch,-1),0,65535).astype(np.uint16)
    pm=a.astype(np.float32);al=pm[...,3:4]/255.0;pm[...,:3]*=al
    out=np.stack([np.asarray(Image.fromarray(pm[...,k],'F').transform((w,h),Image.AFFINE,aff,Image.BICUBIC)) for k in range(4)],-1)
    al=np.clip(out[...,3:4],0,255);rgb=np.where(al>0,out[...,:3]/np.maximum(al,1e-3)*255.0,0)
    return np.clip(np.concatenate([rgb,al],-1)+0.5,0,255).astype(np.uint8)
_rd16=rd16;_rgba8=rgba8
def rd16(p):return _rs(_rd16(p),0) if os.path.expanduser(os.environ['CART3D_ANIM']) in p else _rd16(p)
def rgba8(p):return _rs(_rgba8(p),0) if os.path.expanduser(os.environ['CART3D_ANIM']) in p else _rgba8(p)
def bbox(mask):
    ys,xs=np.nonzero(mask)
    return (xs.min(),ys.min(),xs.max()+1,ys.max()+1) if len(xs) else None
def pack(sys_,quant):
    src=os.path.expanduser(os.environ['CART3D_ANIM']+f'/{sys_}');dst=f'{REPO}/{sys_}/insert'
    os.makedirs(dst,exist_ok=True)
    for f in os.listdir(dst):os.remove(f'{dst}/{f}')
    global FIT
    shell=rgba8(f'{REPO}/{sys_}/shell.png');sb=bbox(shell[...,3]>8)
    n=json.load(open(f'{src}/info.json'))['frames']
    FIT=(1.0,1.0);lit0=rgba8(f'{src}/00-lit.png');cb=bbox(lit0[...,3]>8)
    if os.environ.get('SLOT_TURN_FIT','1')=='1':
        # frame 0 is the shelf pose: resample every frame so its silhouette is shell.png's, to the pixel
        for _ in range(6):
            r=((cb[2]-cb[0])/(sb[2]-sb[0]),(cb[3]-cb[1])/(sb[3]-sb[1]))
            if abs(r[0]-1)<0.5/(sb[2]-sb[0]) and abs(r[1]-1)<0.5/(sb[3]-sb[1]):break
            FIT=(FIT[0]*r[0],FIT[1]*r[1])
            lit0=rgba8(f'{src}/00-lit.png');cb=bbox(lit0[...,3]>8)
    # place shell.png's corner in the canvas by matching the two silhouettes' centres
    ox=round((cb[0]+cb[2])/2-(sb[0]+sb[2])/2);oy=round((cb[1]+cb[3])/2-(sb[1]+sb[3])/2)
    scale=((cb[2]-cb[0])/(sb[2]-sb[0]),(cb[3]-cb[1])/(sb[3]-sb[1]))
    lines=[f'# {n} frames of the cart turning to face the slot; see docs/cart-shells.md','fps = 30']
    if sys_ in FLIP:lines.append('flip = true')
    # A still hold after the last frame (seconds): the cart rests, turned, before it drops.
    if sys_ != 'psp' and os.environ.get('SLOT_TURN_HOLD'):lines.append('hold = '+os.environ['SLOT_TURN_HOLD'])
    total=0;sizes=[];errs=[]
    meta=open(f'{REPO}/{sys_}/meta.toml').read()
    LW=int([l for l in meta.splitlines() if l.startswith('w =')][0].split('=')[1]);LH=int([l for l in meta.splitlines() if l.startswith('h =')][0].split('=')[1])
    # v3 model dirs: the plastic is recoloured per game, from NN-tint.png (light / tint_ref * 128, cover)
    tref=None
    if os.path.exists(f'{src}/00-tint.png'):
        # the last frame is the shelf pose: its plastic sets 128, as the shelf render's does for tint.png
        L=rgba8(f'{src}/{n-1:02}-shell.png').astype(np.float32);T=rgba8(f'{src}/{n-1:02}-tint.png')[...,3]
        sel=(T>240)&(L[...,3]>240);lum_=0.2126*L[...,0]+0.7152*L[...,1]+0.0722*L[...,2]
        tref=float(np.percentile(lum_[sel],70))
    for i in range(n):
        sh=rgba8(f'{src}/{i:02}-shell.png');uv=rd16(f'{src}/{i:02}-uv.png');lit=rgba8(f'{src}/{i:02}-lit.png')
        cover=uv[...,3]
        lum=(0.2126*lit[...,0]+0.7152*lit[...,1]+0.0722*lit[...,2]).astype(np.float32)
        solid=cover>60000
        ref=np.percentile(lum[solid],90) if solid.sum()>50 else 255.0
        shade=np.clip(lum/max(ref,1)*65535,0,65535).astype(np.uint16)
        b=bbox((sh[...,3]>0)|(cover>0))
        x0,y0,x1,y1=b
        s=sh[y0:y1,x0:x1].copy();s[s[...,3]==0]=0
        # The label is flat, so where it lands is one projective map per frame
        # (frame pixel -> label u, v); the PNG keeps only its light and cover.
        cv=cover[y0:y1,x0:x1];uu=uv[y0:y1,x0:x1,0]/65535.0;vv=uv[y0:y1,x0:x1,1]/65535.0
        ys,xs=np.nonzero(cv>64000)
        H=[0,0,0,0,0,0,0,0,1];err=0.0
        if len(xs)>=12:
            X=xs+0.5;Y=ys+0.5;U=uu[ys,xs];V=vv[ys,xs]
            o=np.ones_like(X);z=np.zeros_like(X)
            A=np.vstack([np.stack([X,Y,o,z,z,z,-U*X,-U*Y],1),np.stack([z,z,z,X,Y,o,-V*X,-V*Y],1)])
            r=np.concatenate([U,V]);p=np.linalg.lstsq(A,r,rcond=None)[0];H=list(p)+[1.0]
            d=p[6]*X+p[7]*Y+1;eu=(p[0]*X+p[1]*Y+p[2])/d-U;ev=(p[3]*X+p[4]*Y+p[5])/d-V
            err=float(max(np.abs(eu).max()*LW,np.abs(ev).max()*LH))
            errs.append(err)
        g=np.zeros((y1-y0,x1-x0,2),np.uint8)
        g[...,0]=np.clip(shade[y0:y1,x0:x1]/257,0,255).astype(np.uint8);g[...,1]=(cv//257).astype(np.uint8)
        g[g[...,1]==0]=0
        im=Image.fromarray(s,'RGBA')
        if quant:
            im=im.quantize(colors=256,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE)
        im.save(f'{dst}/{i:02}.png',optimize=True)
        Image.fromarray(g,'LA').save(f'{dst}/{i:02}-map.png',optimize=True)
        if tref:
            tc=rgba8(f'{src}/{i:02}-tint.png')[y0:y1,x0:x1,3].astype(np.float32)
            sl=(0.2126*s[...,0]+0.7152*s[...,1]+0.0722*s[...,2]).astype(np.float32)
            a=np.minimum(tc,s[...,3].astype(np.float32))
            t=np.zeros((y1-y0,x1-x0,2),np.uint8)
            t[...,0]=np.where(a>0,np.clip(sl/tref*128,0,255),0).astype(np.uint8);t[...,1]=a.astype(np.uint8)
            Image.fromarray(t,'LA').save(f'{dst}/{i:02}-tint.png',optimize=True)
            total+=os.path.getsize(f'{dst}/{i:02}-tint.png')
        if os.path.exists(f'{src}/{i:02}-board.png'):
            # the board behind a see-through shell (colour + cover), where the plastic is in front of it
            bd=rgba8(f'{src}/{i:02}-board.png')[y0:y1,x0:x1].copy()
            bd[...,3]=np.minimum(bd[...,3],s[...,3]);bd[bd[...,3]==0]=0
            bim=Image.fromarray(bd,'RGBA')
            # only the board's few colours: a palette keeps it small
            if quant:bim=bim.quantize(colors=64,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE)
            bim.save(f'{dst}/{i:02}-board.png',optimize=True)
            total+=os.path.getsize(f'{dst}/{i:02}-board.png')
        lines.append('uv = '+', '.join(f'{h:.9g}' for h in H))
        lines.append(f'frame = {x0-ox}, {y0-oy}, {x1-x0}, {y1-y0}')
        total+=os.path.getsize(f'{dst}/{i:02}.png')+os.path.getsize(f'{dst}/{i:02}-map.png')
    if sys_ in FLIP:
        last=lines[-1].split('=')[1].split(',');x,y,w,h=map(int,last)
        fits=x>=0 and y>=0 and x+w<=shell.shape[1] and y+h<=shell.shape[0]
        lines.insert(3,f'# last frame {x},{y} {w}x{h} vs shell {shell.shape[1]}x{shell.shape[0]}: {"fits" if fits else "SPILLS"}')
    open(f'{dst}/insert.toml','w').write('\n'.join(lines)+'\n')
    print(sys_,'worst label-pixel error of the flat map: %.2f' % max(errs or [0]))
    return total,scale,(ox,oy),FIT
if __name__=='__main__':
    q='--quant' in sys.argv
    for s in [a for a in sys.argv[1:] if not a.startswith('--')]:
        t,sc,o,fit=pack(s,q);print(f'{s}: {t/1e6:.2f} MB  frame0/shell scale {sc[0]:.4f},{sc[1]:.4f} (fitted from {fit[0]:.4f},{fit[1]:.4f}) origin {o}')
