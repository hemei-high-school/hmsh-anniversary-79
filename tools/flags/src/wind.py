"""沿用 flags.py 的旗面圖層（遮罩、補好的底圖、旗桿遮擋），換掉風的動作。
旗面以旗桿為軸向外鼓起、收回，波由旗頂往下傳到旗尾；一陣風由左往右依序經過整排旗子。
所有時間函數在一個循環內都是整數週期，所以首尾必定相接。
用法：uv run --with opencv-python-headless --with numpy --with pillow python src/wind.py 寬 輸出.mp4 [格數]"""
import sys,subprocess
from multiprocessing import Pool
from pathlib import Path
import cv2,numpy as np
sys.path.insert(0,str(Path(__file__).parent))
import flags
W=int(sys.argv[1]);OUT=sys.argv[2];N=int(sys.argv[3]) if len(sys.argv)>3 else 192
PI2=2*np.pi;D=None
MOVE,SHADE=.30,.45   # 風力：擺幅與皺褶明暗的倍率。1 是明顯飄揚（使用者覺得太假），.3 是微微飄動
F1,F2=2,3           # 一個循環（8 秒）內主波、次波的次數，必須是整數；越小越慢
def init():
    global D
    cv2.setNumThreads(1)
    photo,clean,layers,poles,_=flags.prepare(W);s=W/2200;H=photo.shape[0];clean=cv2.resize(cv2.imread(str(flags.ROOT/'work/plate_1600.png')),(W,H),interpolation=cv2.INTER_AREA);pad=round(90*s);L=[]
    for l in layers:                      # 圖層外擴，容納較大的擺幅
        x0,y0,x1,y1=l['box'];X0,Y0,X1,Y1=max(0,x0-pad),max(0,y0-pad),min(W,x1+pad),min(H,y1+pad)
        b=(y0-Y0,Y1-y1,x0-X0,X1-x1)
        l['alpha']=cv2.copyMakeBorder(l['alpha'],*b,cv2.BORDER_CONSTANT,value=0)
        l['tex']=cv2.copyMakeBorder(l['tex'],*b,cv2.BORDER_REPLICATE)
        l['gy'],l['gx']=np.mgrid[Y0:Y1,X0:X1].astype(np.float32);l['box']=(X0,Y0,X1,Y1);L.append(l)
    D=(photo,clean,L,poles,s)
def field(l,x,y,t,s):
    i=l['i'];r=x-l['p'];ww=l['ww'];sg=np.tanh(r/(.12*ww))
    u=np.clip(np.abs(r)/ww,0,1.3);v=np.clip((y-l['top'])/(l['bot']-l['top']),0,1.15)
    ph=i*2.399;d=t-l['p']/W*.22           # 風由左吹到右，越右邊越晚到
    g=.62+.30*np.cos(PI2*d)+.16*np.cos(PI2*2*d+1.1)            # 陣風 0.3–1.05
    a=PI2*(F1*t-.85*v-.25*u)+ph; b=PI2*(F2*t-1.5*v-.45*u)+ph*1.7
    billow=g*(.20+.26*np.sin(a)+.09*np.sin(b))*v**.8           # 以旗桿為軸的鼓起與收回
    free=np.clip(u*1.6,0,1)*v**1.3
    dx=r*billow+s*20*g*free*np.sin(a-.6)+s*5*g*free*np.sin(b)
    dy=-np.abs(r)*g*(.16+.16*np.sin(a-.9))*v+s*5*g*free*np.sin(b+.5)   # 鼓起時旗尾往上提
    # 皺褶明暗：斜向的布紋隨同一道波移動；亮面寬、暗面窄，比較像布
    c=np.sin(PI2*(F1*t-1.05*v-.75*u)+ph+.5);e=np.sin(PI2*(F2*t-1.7*v-1.2*u)+ph*1.7)
    shade=1+g*np.clip(u*2.2,0,1)*(.3+.7*np.clip(v*2,0,1))*(.13*c-.17*np.clip(-c,0,1)**2+.07*e)
    return dx*MOVE,dy*MOVE,1+(shade-1)*SHADE
def frame(k):
    photo,clean,L,poles,s=D;t=k/N;f=clean.astype(np.float32).copy()
    for l in L:
        gx,gy=l['gx'],l['gy'];mx,my=gx.copy(),gy.copy()
        for _ in range(14):
            dx,dy,_s=field(l,mx,my,t,s);mx=.35*mx+.65*(gx-dx);my=.35*my+.65*(gy-dy)
        _,_,sh=field(l,mx,my,t,s);x0,y0,x1,y1=l['box'];rx,ry=(mx-x0).astype(np.float32),(my-y0).astype(np.float32)
        A=cv2.remap(l['alpha'],rx,ry,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)[:,:,None]
        T=np.clip(cv2.remap(l['tex'],rx,ry,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)*sh[:,:,None],0,255)
        r=f[y0:y1,x0:x1];f[y0:y1,x0:x1]=r*(1-A)+T*A
    f=f*(1-poles[:,:,None])+photo*poles[:,:,None]
    return np.clip(f,0,255).astype(np.uint8).tobytes()
if __name__=='__main__':
    H=round(1650*W/2200)
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(N//8),'-i','-','-an','-c:v','libx264','-preset','slow','-qp',sys.argv[4] if len(sys.argv)>4 else '14','-x264-params','ipratio=1:pbratio=1:aq-mode=0','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-pix_fmt','yuv420p','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
    with Pool(6,init) as q:
        for b in q.imap(frame,range(N),4):p.stdin.write(b)
    p.stdin.close();p.wait()
