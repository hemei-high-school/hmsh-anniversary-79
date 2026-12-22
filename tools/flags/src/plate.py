"""把生圖得到的無旗場景對位、校色後，只填進旗子遮住的範圍；輸出 work/plate_1600.png。"""
import sys;from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
import cv2,numpy as np,flags
W=1600;photo,clean,L,poles,_=flags.prepare(W);H=photo.shape[0]
u=np.zeros((H,W),np.float32)
for l in L:
    x0,y0,x1,y1=l['box'];u[y0:y1,x0:x1]=np.maximum(u[y0:y1,x0:x1],l['alpha'])
hole=cv2.dilate((u>.02).astype(np.uint8),np.ones((13,13),np.uint8))
g=cv2.resize(cv2.imread('plate/gen.jpg'),(W,H),interpolation=cv2.INTER_CUBIC)
gr=lambda a:cv2.GaussianBlur(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY),(0,0),1.5).astype(np.float32)
M=np.eye(3,dtype=np.float32)
cc,M=cv2.findTransformECC(gr(photo),gr(g),M,cv2.MOTION_HOMOGRAPHY,(3,200,1e-6),(1-hole)*255,5)
g=cv2.warpPerspective(g,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
# 區域細部對位：旗子周圍用光流再修一次，洞內的位移由周圍平滑帶入
fl=cv2.calcOpticalFlowFarneback(gr(photo).astype(np.uint8),gr(g.clip(0,255).astype(np.uint8)).astype(np.uint8),None,.5,4,31,5,7,1.5,0)
k=(1-hole).astype(np.float32);bl=lambda a,s:cv2.GaussianBlur(a,(0,0),s);w=bl(k,22)+1e-3
fl=np.dstack([bl(fl[...,c]*k,22)/w for c in (0,1)]);yy,xx=np.mgrid[:H,:W].astype(np.float32)
g=cv2.remap(g,xx+fl[...,0],yy+fl[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
# 校色：以洞外周圍的平均色與對比為準
P=photo.astype(np.float32);w=(bl(k,30)+1e-3)[...,None];k3=k[...,None]
mp=bl(P*k3,30)/w;mg=bl(g*k3,30)/w;g=g+(mp-mg)
hp=lambda a:a-bl(a,1.2);ns=hp(P)[~hole.astype(bool)].std()/max(hp(g)[~hole.astype(bool)].std(),1)
# 補回印刷顆粒：取牆面一塊的高頻平鋪
if ns>1.05:
    t=hp(P)[760:860,130:270];t=np.tile(np.block([[[t],[t[:,::-1]]],[[t[::-1]],[t[::-1,::-1]]]]) if False else np.concatenate([np.concatenate([t,t[:,::-1]],1),np.concatenate([t[::-1],t[::-1,::-1]],1)],0),(8,8,1))[:H,:W];g=g+t*min(.6,ns-1)
m=bl(hole.astype(np.float32),2.0)[...,None]
out=np.clip(P*(1-m)+g*m,0,255).astype(np.uint8);cv2.imwrite('work/plate_1600.png',out)
print('ecc',round(float(cc),4),'flow max px',round(float(np.abs(fl).max()),2),'grain',round(float(ns),2))
