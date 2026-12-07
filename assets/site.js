/* 7ogether 9o 共用腳本：年輪產生器、依序進場、視差。 */
(function(){
  const root=document.documentElement;
  const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  root.classList.add('js');
  if(!reduce) root.classList.add('motion');
  const clamp=v=>v<0?0:v>1?1:v;

  /* 樹幹剖面：樹心＋n 道年輪（最外圈＝今年，橙色實線）＋樹皮＋一道乾裂。
     每一圈的半徑 = 上一圈 + 當年的寬度，所以年輪永遠不會交叉；
     寬度朝某一側較寬（偏心），越外圈輪廓越不圓，這是真實樹幹的樣子。
     seed 固定，所以每次畫出來的形狀都一樣。
     set(y)：y 是「長到第幾年」（0～n，可帶小數），每一圈從上一圈的位置往外長出來。 */
  function rings(svg,opt){
    opt=opt||{};
    const n=opt.n||80, inner=opt.inner||62, outer=opt.outer||452, K=180, TAU=Math.PI*2;
    let s=opt.seed||79;
    const R=()=>(s=s*16807%2147483647)/2147483647;
    const NS='http://www.w3.org/2000/svg';
    const el=(tag,cls,d)=>{const e=document.createElementNS(NS,tag);e.setAttribute('class',cls);if(d)e.setAttribute('d',d);svg.appendChild(e);return e};
    svg.setAttribute('viewBox','-500 -500 1000 1000');

    const th0=R()*TAU, ecc=.2, lob=[R()*TAU,R()*TAU,R()*TAU];
    const shape=t=>1+.06*Math.sin(2*t+lob[0])+.03*Math.sin(3*t+lob[1])+.015*Math.sin(5*t+lob[2]);
    const ang=[];for(let k=0;k<K;k++)ang.push(k/K*TAU);
    /* 每年寬度：大多數年份正常，偶爾一兩年特別窄（乾旱年）或特別寬 */
    const inc=[];
    for(let i=0;i<n;i++){
      let w=.6+R()*.8; if(R()<.08)w*=.45; if(R()<.06)w*=1.5;
      const pa=R()*TAU,pb=R()*TAU,na=.06+R()*.1;
      inc.push(ang.map(t=>w*(1+ecc*Math.cos(t-th0))*shape(t)*(1+na*Math.sin(3*t+pa)+na*.6*Math.sin(7*t+pb))));
    }
    const sum=ang.map((_,k)=>inc.reduce((a,row)=>a+row[k],0));
    const sc=(outer-inner)/Math.max(...sum);
    const pt=(r,t)=>(r*Math.cos(t)).toFixed(1)+' '+(r*Math.sin(t)).toFixed(1);
    const path=rs=>'M'+rs.map((r,k)=>pt(r,ang[k])).join('L')+'Z';

    const core=ang.map(t=>inner*(1+.04*Math.sin(2*t+lob[0])));
    el('path','core',path(core));
    const radii=[core];let cur=core.slice();
    for(let i=0;i<n;i++){cur=cur.map((r,k)=>r+inc[i][k]*sc);radii.push(cur)}
    const mean=a=>a.reduce((x,y)=>x+y,0)/a.length;

    /* 樹皮：最外圈外側一道粗糙的帶狀，外緣有不規則的凹凸 */
    const last=radii[n];
    let rough=0;
    const barkOut=last.map(r=>{rough=rough*.7+(R()-.5)*.3;return r+16+10*Math.abs(rough)+4*R()});
    barkOut[K-1]=(barkOut[K-1]+barkOut[0])/2;
    const barkIn=last.map(r=>r+4);
    const bark=el('path','bark',path(barkOut)+'M'+barkIn.map((r,k)=>pt(r,ang[k])).reverse().join('L')+'Z');
    bark.setAttribute('fill-rule','evenodd');
    /* 乾裂：從樹皮往樹心的細 V 字 */
    const kc=Math.floor(R()*K), tc=ang[kc], rc=barkOut[kc]-6;
    const crack=el('path','crack','M'+pt(rc,tc-.018)+'L'+pt(radii[Math.floor(n*.5)][kc],tc+.004)+'L'+pt(rc,tc+.02));

    const paths=[];
    for(let i=0;i<n;i++){
      const p=el('path',i===n-1?'ring rnow':((i+1)%10===0?'ring r10':'ring'),path(radii[i+1]));
      p.dataset.k=(mean(radii[i])/mean(radii[i+1])).toFixed(4);
      p.style.opacity=0;paths.push(p);
    }
    const lastF=new Array(n).fill(-1);
    function set(y){
      y=Math.max(0,Math.min(n,y));
      for(let i=0;i<n;i++){
        const f=clamp(y-i); if(f===lastF[i])continue; lastF[i]=f;
        const k=+paths[i].dataset.k, e=1-Math.pow(1-f,3);
        paths[i].style.opacity=f>0?Math.min(1,f*2.5):0;
        paths[i].setAttribute('transform','scale('+(k+(1-k)*e).toFixed(4)+')');
      }
      const fb=clamp(y-(n-1));
      bark.style.opacity=fb; crack.style.opacity=fb;
      if(opt.onYear)opt.onYear(Math.floor(y+1e-6));
    }
    set(0);
    return {set,paths};
  }

  /* 捲動：所有回呼共用一個 requestAnimationFrame */
  const subs=[];let ticking=false;
  function onScroll(fn){subs.push(fn)}
  addEventListener('scroll',()=>{if(ticking)return;ticking=true;requestAnimationFrame(()=>{ticking=false;subs.forEach(f=>f())})},{passive:true});
  addEventListener('resize',()=>subs.forEach(f=>f()));

  function boot(){
    /* 線條圖示：每段線都設 pathLength=1，才能用同一組 dash 規則描繪 */
    document.querySelectorAll('.ic *').forEach(e=>e.setAttribute('pathLength','1'));
    /* 依序：同一個 data-stagger 容器內的 data-r 依出現順序編號 */
    document.querySelectorAll('[data-stagger]').forEach(g=>{
      g.querySelectorAll('[data-r]').forEach((e,i)=>e.style.setProperty('--i',i));
    });
    const io=new IntersectionObserver(es=>es.forEach(e=>{
      if(e.isIntersecting){e.target.classList.add('in');io.unobserve(e.target)}
    }),{rootMargin:'0px 0px -10% 0px',threshold:.12});
    document.querySelectorAll('[data-r]:not([data-manual]),.ic[data-r-self]').forEach(e=>io.observe(e));

    /* 照片：檔案不存在時移除 img，露出底色與檔名提示 */
    document.querySelectorAll('.ph img').forEach(img=>{
      const miss=()=>{img.parentNode.classList.add('empty');img.remove()};
      if(img.complete&&!img.naturalWidth)miss(); else img.addEventListener('error',miss);
    });

    /* 視差：元素中心離視窗中心越遠，位移越大；三層速度造成交錯 */
    const par=[...document.querySelectorAll('[data-speed]')];
    if(!reduce&&par.length){
      const run=()=>{
        const on=innerWidth>=960, h=innerHeight/2;
        par.forEach(e=>{
          if(!on){e.style.transform='';return}
          const r=e.getBoundingClientRect();
          const off=(r.top+r.height/2-h)*parseFloat(e.dataset.speed);
          e.style.transform='translate3d(0,'+off.toFixed(1)+'px,0)';
        });
      };
      onScroll(run);run();
    }
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();

  window.HM={rings,onScroll,reduce,clamp};
})();
