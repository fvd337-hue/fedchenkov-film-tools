#!/usr/bin/env python3
"""FEDCHENKOV FILM — Time Trail: independent, adjustable temporal streak effect.
No proprietary plug-in or code. One original video, no audio by default.
Works with the installed OpenCV/NumPy and FFmpeg; input uses autorotation.
"""
import argparse, subprocess as sp, pathlib, numpy as np, cv2 as cv
from collections import deque
def smooth(a,lo,hi):
    x=np.clip((a-lo)/(hi-lo),0,1); return x*x*(3-2*x)
def run(args):
    W,H=args.width,args.height; fps=args.fps
    if W<128 or H<128 or W%4 or H%4 or fps<1 or args.duration<=0 or args.start<0:
        raise ValueError("width and height must be multiples of four, >=128; fps/duration positive; start nonnegative")
    if args.history<1 or args.history>60 or args.length<=0 or args.length>1 or args.strength<0 or args.gamma<=0 or min(args.radius_x,args.radius_y)<=0:
        raise ValueError("invalid effect settings")
    if pathlib.Path(args.input).resolve()==pathlib.Path(args.output).resolve():
        raise ValueError("input and output must be different files")
    N=round(args.duration*fps); sz=W*H*3
    ff=args.ffmpeg
    dest=pathlib.Path(args.output); dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists(): raise FileExistsError(dest)
    before=dest.with_name(dest.stem+'_before.mp4')
    compare=dest.with_name(dest.stem+'_compare.mp4')
    if before.exists() or compare.exists(): raise FileExistsError('Comparison already exists')
    raw=sp.Popen([ff,'-v','error','-ss',str(args.start),'-i',args.input,'-map','0:v:0','-an','-vf',f'fps={fps},scale={W}:{H}:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2,setsar=1','-frames:v',str(N),'-pix_fmt','bgr24','-f','rawvideo','-'],stdout=sp.PIPE)
    def encoder(path,w,h):
        return sp.Popen([ff,'-nostdin','-v','error','-n','-f','rawvideo','-pixel_format','bgr24','-video_size',f'{w}x{h}','-framerate',str(fps),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',str(path)],stdin=sp.PIPE)
    # Work at half size for broad streak; sharp unblurred base retains original resolution.
    w,h=W//2,H//2
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    xx=(xx/w-args.center_x)/args.radius_x; yy=(yy/h-args.center_y)/args.radius_y
    roi=1-smooth(np.sqrt(xx*xx+yy*yy),.7,1.15)
    length=max(5,int(args.length*h)); length+=1-length%2
    k=np.arange(length,dtype=np.float32)
    # An optical-like asymmetric streak: long tail upward + soft short core.
    kernel=np.exp(-k/max(3.,length*.25)); kernel/=kernel.sum()
    kx=cv.getGaussianKernel(9,1.65,cv.CV_32F).reshape(-1)
    def streak(image,alpha):
        weighted=image*alpha[...,None]
        # Correlation samples lower rows to produce a streak above the object.
        c=cv.sepFilter2D(weighted,-1,kx,kernel,anchor=(-1,0),borderType=cv.BORDER_REFLECT)
        a=cv.sepFilter2D(alpha,-1,kx,kernel,anchor=(-1,0),borderType=cv.BORDER_REFLECT)
        return c,a
    hist=deque(maxlen=args.history); lumhist=deque(maxlen=args.history)
    output=encoder(dest,W,H); original=encoder(before,W,H); CW,CH=540,960
    if H/W<1.6: CW,CH=W//2,H//2
    ab=encoder(compare,CW*2,CH)
    frames=0
    try:
        for i in range(N):
            b=raw.stdout.read(sz)
            if len(b)!=sz: break
            base=np.frombuffer(b,dtype=np.uint8).reshape(H,W,3)
            # Same restrained exposure curve on BOTH panels (optional).
            if args.gamma!=1:
                base=np.uint8(np.clip((base.astype(np.float32)/255)**args.gamma*255+.5,0,255))
            small=cv.resize(base,(w,h),interpolation=cv.INTER_AREA).astype(np.float32)/255.
            lum=cv.cvtColor(small,cv.COLOR_BGR2GRAY)
            hist.appendleft(small); lumhist.appendleft(lum)
            weights=np.exp(-np.arange(len(hist))/max(1,args.history*.48)); weights/=weights.sum()
            trail=np.zeros_like(small); alpha=np.zeros_like(lum)
            for j,(im,lu) in enumerate(zip(hist,lumhist)):
                motion=smooth(np.abs(lu-lum),.015,.15)
                # The matte is softly limited to the main subject; stationary detail is attenuated.
                bright=smooth(lu,.19,.66)
                matte=roi*bright*(.33+.67*motion)
                tc,ta=streak(im,matte)
                trail+=weights[j]*tc; alpha+=weights[j]*ta
            # Expand and layer the temporal streak over the pristine base. Normalised chroma keeps
            # the light coming from the actual subject, rather than inventing a coloured overlay.
            trail=cv.resize(trail,(W,H),interpolation=cv.INTER_LINEAR)
            alpha=cv.resize(alpha,(W,H),interpolation=cv.INTER_LINEAR)
            src=base.astype(np.float32)/255.
            # Moderate ghost/motion exposure, then subtle highlight lift. Alpha-driven so that
            # dark scenes remain dark. Add a slight soft body trail without smearing the core.
            color=trail/(alpha[...,None]+1e-5)
            a=np.minimum(.62,args.strength*alpha*1.12)[...,None]
            res=src*(1-a)+color*a
            res=1-(1-res)*(1-np.minimum(.42,args.strength*.55*trail))
            after=np.uint8(np.clip(res*255+.5,0,255))
            original.stdin.write(base.tobytes()); output.stdin.write(after.tobytes())
            l=cv.resize(base,(CW,CH),interpolation=cv.INTER_AREA); r=cv.resize(after,(CW,CH),interpolation=cv.INTER_AREA)
            panel=np.hstack([l,r]); cv.line(panel,(CW,0),(CW,CH),(220,220,220),2)
            for j,label in enumerate(('BEFORE','TIME TRAIL')):
                x=j*CW+22; cv.rectangle(panel,(x-8,CH-77),(x+245,CH-22),(6,6,6),-1)
                cv.putText(panel,label,(x,CH-39),cv.FONT_HERSHEY_DUPLEX,.84,(247,240,225),1,cv.LINE_AA)
            ab.stdin.write(panel.tobytes())
            frames+=1
            if i%25==0: print('frame',i,flush=True)
    finally:
        raw.stdout.close(); raw.wait()
        for p in (original,output,ab): p.stdin.close()
        for p in (original,output,ab):
            if p.wait()!=0: raise RuntimeError('encode failed')
    print(f'{frames} frames at {fps}fps, {frames/fps:.2f} seconds.')
    if frames!=N: raise RuntimeError('Unexpected truncated input')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('input'); p.add_argument('output')
    p.add_argument('--ffmpeg',default='ffmpeg'); p.add_argument('--start',type=float,default=0);p.add_argument('--duration',type=float,default=4);p.add_argument('--fps',type=int,default=25)
    p.add_argument('--width',type=int,default=1080); p.add_argument('--height',type=int,default=1920)
    p.add_argument('--strength',type=float,default=1.6); p.add_argument('--history',type=int,default=6)
    p.add_argument('--length',type=float,default=.22);p.add_argument('--gamma',type=float,default=1.0)
    p.add_argument('--center-x',type=float,default=.5);p.add_argument('--center-y',type=float,default=.43)
    p.add_argument('--radius-x',type=float,default=.49);p.add_argument('--radius-y',type=float,default=.54)
    run(p.parse_args())
