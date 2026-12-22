"""Photo-textured, independently pinned cloth layers. Run with uv; see README."""
import argparse,json,subprocess,math
from pathlib import Path
import cv2
import numpy as np
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
LEFT=[
[(87,124),(102,158),(100,208),(116,250),(128,379),(125,455),(104,483),(78,496),(44,519),(31,527),(23,512),(35,414),(47,325),(58,308),(75,230)],
[(145,94),(180,138),(201,170),(213,194),(255,233),(257,402),(248,441),(213,497),(187,491),(147,475)],
[(266,96),(296,122),(325,153),(337,196),(357,244),(380,299),(379,346),(324,374),(341,419),(348,467),(341,493),(307,501),(279,498),(266,381)],
[(431,115),(431,157),(455,169),(480,213),(523,253),(544,292),(548,323),(502,319),(471,336),(469,494),(454,523),(429,478),(397,444),(384,393),(374,278),(397,229),(414,175)],
[(655,111),(643,171),(627,222),(615,276),(590,329),(589,405),(601,463),(614,522),(628,573),(641,580),(655,555),(672,521),(695,494),(690,441),(732,397),(774,335),(753,313),(723,277),(703,233),(666,231)],
[(950,100),(976,151),(1000,194),(1028,250),(1045,298),(1071,368),(1101,449),(1093,480),(1078,498),(1021,480),(974,462),(941,441),(941,350),(907,310),(922,269),(939,219)] ]
RIGHT=[
[(65,80),(58,141),(34,198),(23,252),(24,297),(41,401),(52,468),(126,489),(129,438),(163,365),(190,313),(211,273),(217,245),(176,251),(127,242),(87,227)],
[(338,78),(326,106),(320,147),(324,187),(335,222),(329,266),(347,290),(366,404),(413,399),(449,421),(474,396),(462,359),(434,297),(413,250),(398,232),(398,175),(389,138),(364,134),(350,166)],
[(623,78),(639,117),(653,166),(663,204),(668,251),(682,294),(694,340),(722,361),(758,387),(765,398),(751,423),(742,458),(717,506),(687,565),(670,598),(650,612),(633,613),(631,502),(621,445),(618,390),(620,339),(620,307),(614,274),(611,218),(613,169)],
[(824,115),(843,161),(860,203),(877,242),(893,304),(916,373),(925,415),(907,435),(876,455),(846,475),(809,494),(794,501),(770,514),(765,485),(754,459),(784,438),(808,411)],
[(972,140),(988,182),(989,219),(1000,243),(1004,291),(1016,336),(1034,366),(1035,464),(1027,536),(1021,604),(999,632),(996,677),(971,654),(963,615),(959,536),(955,440),(952,337),(953,272),(963,230)],
[(1037,155),(1046,176),(1051,221),(1050,265),(1059,304),(1071,350),(1078,409),(1080,465),(1086,532),(1082,592),(1052,609),(1026,628),(1005,624),(1018,563),(1024,500),(1029,446),(1034,384),(1035,313)]]
POLES=[(423,918,430,1400),(466,919,470,1415),(544,898,552,1430),(665,898,673,1440),(811,897,819,1450),(1005,895,1009,1450),(1228,893,1240,1450),(1414,895,1427,1430),(1597,902,1617,1430),(1720,903,1738,1430),(1833,929,1829,1400),(1870,938,1876,1390)]

def prepare(width):
    s=width/2200; h=round(1650*s)
    photo=cv2.imread(str(ROOT/'source.jpg')); full=photo.copy(); masks=[]
    for idx,poly in enumerate(LEFT+RIGHT):
        pts=np.array(poly,np.float32)/1.5+([370,860] if idx<6 else [1180,860])
        mask=np.zeros(photo.shape[:2],np.uint8); cv2.fillPoly(mask,[pts.astype(np.int32)],255)
        # The hand-traced boundary is refined only in a four-pixel band.
        er=cv2.erode(mask,np.ones((7,7),np.uint8)); di=cv2.dilate(mask,np.ones((9,9),np.uint8))
        gc=np.where(di>0,cv2.GC_PR_BGD,cv2.GC_BGD).astype(np.uint8)
        gc[mask>0]=cv2.GC_PR_FGD;gc[er>0]=cv2.GC_FGD
        x,y,w,hh=cv2.boundingRect(di); roi=(slice(y,y+hh),slice(x,x+w))
        cv2.grabCut(photo[roi].copy(),gc[roi],None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK)
        mask=np.where((gc==1)|(gc==3),255,0).astype(np.uint8); masks.append(mask)
    # Recover saturated red fringe missed by the hand tracing. Assign each
    # recovered pixel to its nearest flag, never to a new synthetic flag.
    distances=np.stack([cv2.distanceTransform((m==0).astype(np.uint8),cv2.DIST_L2,3) for m in masks])
    owner=np.argmin(distances,axis=0);dist=np.min(distances,axis=0)
    b,g,r=cv2.split(photo.astype(np.float32))
    red=(r>1.45*g)&(r>1.20*b)&(r>110)&(dist<19)
    for i in range(12): masks[i][red&(owner==i)]=255
    polemask=np.zeros(photo.shape[:2],np.uint8)
    for x,y,xx,yy in POLES:
        for row in range(y,yy):
            cx=x+(xx-x)*(row-y)/(yy-y)
            lo=max(0,round(cx)-9);hi=min(photo.shape[1],round(cx)+10)
            pix=photo[row,lo:hi].astype(float)
            bright=(pix[:,0]>125)&(pix[:,1]>170)&(pix[:,2]>175)&((pix.max(axis=1)-pix.min(axis=1))<100)
            candidates=np.where(bright)[0]
            if len(candidates):
                seed=candidates[np.argmin(np.abs(candidates+lo-cx))]
                a=seed;b=seed
                while a>0 and bright[a-1]:a-=1
                while b+1<len(bright) and bright[b+1]:b+=1
                polemask[row,lo+a:lo+b+1]=255
    # Keep the original foreground poles, including their aged texture.
    union=np.maximum.reduce(masks)
    # Foliage in front of the two central flags remains an original static occluder.
    b,g,r=cv2.split(photo.astype(float))
    yy,xx=np.mgrid[:photo.shape[0],:photo.shape[1]]
    tree=(xx>945)&(xx<1350)&(yy>900)&(yy<1310)&(g>.90*r)&(g>1.12*b)&(r>55)
    # polemask[tree]=255  旗子在樹的前面，原本把旗面上的雜點誤判成樹葉
    removal=cv2.dilate(union,np.ones((5,5),np.uint8))
    clean=cv2.inpaint(photo,removal,5,cv2.INPAINT_TELEA)
    photo=cv2.resize(photo,(width,h),interpolation=cv2.INTER_AREA)
    clean=cv2.resize(clean,(width,h),interpolation=cv2.INTER_AREA)
    polemask=cv2.resize(polemask,(width,h),interpolation=cv2.INTER_AREA)/255.
    layers=[]
    for i,mask in enumerate(masks):
        mask=cv2.resize(mask,(width,h),interpolation=cv2.INTER_AREA)/255.
        yy,xx=np.where(mask>.01); pad=round(35*s)
        x0=max(0,xx.min()-pad);x1=min(width,xx.max()+pad+1);y0=max(0,yy.min()-pad);y1=min(h,yy.max()+pad+1)
        a=mask[y0:y1,x0:x1].astype(np.float32)
        # Extend foreground colour beneath fractional alpha to prevent light fringes.
        tex=photo[y0:y1,x0:x1].copy()
        holes=(a<.99).astype(np.uint8)*255
        tex=cv2.inpaint(tex,holes,3,cv2.INPAINT_TELEA).astype(np.float32)
        tex[a>.99]=photo[y0:y1,x0:x1][a>.99]
        # White mast pixels are foreground occluders, not cloth texture.
        # Fill them underneath the fixed original mast before displacement.
        hidden=((polemask[y0:y1,x0:x1]>.1)&(a>.01)).astype(np.uint8)*255
        tex=cv2.inpaint(tex.astype(np.uint8),hidden,4,cv2.INPAINT_TELEA).astype(np.float32)
        gy,gx=np.mgrid[y0:y1,x0:x1].astype(np.float32)
        p=POLES[i][0]*s;top=yy.min(); bot=yy.max();ww=max(abs(xx.min()-p),abs(xx.max()-p))
        layers.append(dict(i=i,box=(x0,y0,x1,y1),alpha=a,tex=tex,gx=gx,gy=gy,p=p,top=top,bot=bot,ww=ww))
    support=cv2.resize(removal,(width,h),interpolation=cv2.INTER_NEAREST)>0
    support=cv2.dilate(support.astype(np.uint8),np.ones((round(66*s)|1,round(66*s)|1),np.uint8))>0
    # No changes outside the explicitly declared flag envelopes.
    return photo,clean,layers,polemask,support

def render(data,t,strength):
    photo,clean,layers,poles,support=data; s=photo.shape[1]/2200
    frame=clean.astype(np.float32).copy()
    for l in layers:
        i=l['i'];gx=l['gx'];gy=l['gy'];p=l['p'];ww=l['ww'];phase=i*1.713
        def field(x,y):
            u=np.clip(np.abs(x-p)/ww,0,1.25)
            v=np.clip((y-l['top'])/(l['bot']-l['top']),0,1)
            # The mast seam is pinned; travelling modes propagate toward the free edge.
            free=(1-np.exp(-u*3.0))*(.3+.7*v)
            a=2*np.pi*(3*t-.65*u-.30*v)+phase
            b=2*np.pi*(5*t-.95*u-.60*v)+phase*.73
            gust=.78+.22*np.cos(2*np.pi*t-.9)
            dx=strength*min(s*(13+3*np.sin(i)),ww*.09)*free*gust*(np.sin(a)+.38*np.sin(b))
            dy=strength*s*5*free*gust*(np.cos(a+.4)+.23*np.cos(b))
            shade=1+strength*free*(.145*np.cos(a)+.055*np.cos(b)+.035*np.cos(2*b+.7))
            return dx,dy,shade
        mx=gx.copy();my=gy.copy()
        for _ in range(10):
            dx,dy,_=field(mx,my);mx=gx-dx;my=gy-dy
        dx,dy,shade=field(mx,my); x0,y0,x1,y1=l['box']
        rx=(mx-x0).astype(np.float32);ry=(my-y0).astype(np.float32)
        alpha=cv2.remap(l['alpha'],rx,ry,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
        tex=cv2.remap(l['tex'],rx,ry,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        tex=np.clip(tex*shade[:,:,None],0,255)
        a=alpha[:,:,None]
        frame[y0:y1,x0:x1]=frame[y0:y1,x0:x1]*(1-a)+tex*a
    frame=frame*(1-poles[:,:,None])+photo*poles[:,:,None]
    frame[~support]=photo[~support]
    return np.clip(frame,0,255).astype(np.uint8)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--width',type=int,default=800);ap.add_argument('--name',default='trial1');ap.add_argument('--strength',type=float,default=1);ap.add_argument('--frames',type=int,default=96);args=ap.parse_args()
    out=ROOT/'out' if args.width==1600 else ROOT/'work';out.mkdir(exist_ok=True)
    data=prepare(args.width);n=args.frames;fps=n//8;h=data[0].shape[0]
    proc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{args.width}x{h}','-r',str(fps),'-i','-','-an','-c:v','libx264','-preset','slow','-qp','10','-x264-params','ipratio=1:pbratio=1:aq-mode=0','-pix_fmt','yuv420p','-movflags','+faststart',str(out/(args.name+'.mp4'))],stdin=subprocess.PIPE)
    frames=[];prev=None;diffs=[];outside=0
    picks=[int(k*n/12) for k in range(12)]
    for k in range(n):
        fr=render(data,k/n,args.strength);proc.stdin.write(fr.tobytes())
        outside=max(outside,int(np.abs(fr[~data[4]].astype(np.int16)-data[0][~data[4]]).max()))
        if prev is not None:diffs.append(float(np.abs(fr[data[4]].astype(float)-prev[data[4]]).mean()))
        if k==0:first=fr.copy();cv2.imwrite(str(out/(('poster' if args.width==1600 else args.name+'_full')+'.jpg')),fr,[cv2.IMWRITE_JPEG_QUALITY,96])
        if k in picks:frames.append(fr)
        prev=fr
    proc.stdin.close();proc.wait()
    wrap=float(np.abs(first[data[4]].astype(float)-prev[data[4]]).mean())
    # Whole row of flags in each tile. No temporal interpolation.
    tiles=[]
    for k,fr in enumerate(frames):
        crop=fr[round(890*args.width/2200):round(1320*args.width/2200),round(375*args.width/2200):round(1915*args.width/2200)]
        crop=cv2.resize(crop,(770,215));canvas=np.full((245,770,3),30,np.uint8);canvas[30:]=crop
        cv2.putText(canvas,f'{k*8/12:.2f} s',(12,21),cv2.FONT_HERSHEY_SIMPLEX,.55,(240,240,240),1,cv2.LINE_AA);tiles.append(canvas)
    contact=np.vstack([np.hstack(tiles[r:r+3]) for r in range(0,12,3)])
    cv2.imwrite(str(out/('contact.jpg' if args.width==1600 else args.name+'_contact.jpg')),contact,[cv2.IMWRITE_JPEG_QUALITY,95])
    for j in [0,3,7]:cv2.imwrite(str(ROOT/'work'/(args.name+f'_detail{j}.jpg')),frames[j][round(900*args.width/2200):round(1300*args.width/2200),round(700*args.width/2200):round(1370*args.width/2200)])
    cv2.imwrite(str(ROOT/'work'/(args.name+'_clean.jpg')),data[1]);cv2.imwrite(str(ROOT/'work'/(args.name+'_support.png')),data[4].astype(np.uint8)*255)
    metrics=dict(outside_lossless_max=outside,adjacent_mean=float(np.mean(diffs)),adjacent_min=float(np.min(diffs)),adjacent_max=float(np.max(diffs)),wrap_mean=wrap,wrap_over_adjacent_mean=wrap/np.mean(diffs),period_endpoint_max=int(np.abs(render(data,1,args.strength).astype(int)-first.astype(int)).max()),frames=n,fps=fps,size=[args.width,h],bytes=(out/(args.name+'.mp4')).stat().st_size)
    (out/(args.name+'_metrics.json')).write_text(json.dumps(metrics,indent=2));print(json.dumps(metrics,indent=2))
if __name__=='__main__':main()
