/* 起風的老照片：在 <img data-live> 上疊一層 WebGL 畫布，讓照片裡的枝葉、旗子、影子輕輕動，
   校舍不動；再加上很慢的推近、雲影飄過、滑鼠移動時的前後景視差。

   data-wind="cx,cy,rx,ry,amp; …"  會動的橢圓區域（最多 4 個）。座標是照片比例 0–1，左上角為 0,0；
                                   amp 是擺動強度，1 為一般樹枝，旗子可到 1.6，地上影子約 .5。
   data-people="x,腳底y,身高; …"      照片裡遠處的小人物，逐一微微移動：腳大致固定，身體左右微傾、兩腿微開合，每人節奏不同。
   data-focus="x,y"                裁切時保留的重心，預設 .5,.5（寫法同 object-position）。
   原本的 <img> 一直留在底下：不支援 WebGL、系統設定「減少動態」、或用檔案總管直接開啟時，就看到靜態照片。 */
(function(){
  if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  const VS='attribute vec2 p;varying vec2 v;void main(){v=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0.,1.);}';
  const FS=`precision highp float;
varying vec2 v;uniform sampler2D tex;uniform vec2 cov,foc,ptr;uniform float t,asp;uniform vec4 w[4];uniform float amp[4];
#if NP>0
uniform vec3 pp[NP];uniform vec2 band;
#endif
void main(){
  float zoom=1.05+.035*sin(t*.07);
  vec2 uv=foc*(1.-cov)+v*cov;
  uv=(uv-.5)/zoom+.5;
  float near=smoothstep(.45,1.,uv.y);
  uv+=ptr*mix(-.004,.010,near);
  float m=0.;
  for(int i=0;i<4;i++){float d=length((uv-w[i].xy)/w[i].zw);m+=amp[i]*(1.-smoothstep(.35,1.,d));}
  float gust=.55+.45*sin(t*.31+uv.x*2.)*sin(t*.17+1.);
  vec2 s=vec2(uv.x*asp,uv.y);
  vec2 o=vec2(sin(t*1.1+s.x*5.+s.y*3.)+.45*sin(t*2.3+s.x*13.-s.y*9.),
              .55*sin(t*.9+s.x*6.+1.7)+.35*sin(t*2.7+s.x*17.+s.y*5.));
  uv+=o*m*gust*vec2(.0030/asp,.0030);
#if NP>0
  if(uv.y>band.x&&uv.y<band.y){
    vec2 q=vec2(0.);float W=0.;
    for(int i=0;i<NP;i++){
      vec3 k=pp[i];float hh=(k.y-uv.y)/k.z, dx=(uv.x-k.x)*asp/k.z;        // hh：腳底 0、頭頂 1；dx：離身體中線幾個身高
      float a=(1.-smoothstep(.28,.55,abs(dx)))*smoothstep(-.22,-.02,hh)*(1.-smoothstep(1.05,1.3,hh));
      if(a<=0.)continue;
      float f=float(i),ph=f*2.399,sp=1.5+.5*sin(f*1.7);
      float go=.35+.65*smoothstep(-.3,.7,sin(t*.43+f*1.3));               // 一陣動、一陣停
      float up=clamp(hh,0.,1.), leg=1.-smoothstep(.35,.55,up);
      float sway=sin(t*sp+ph)+.35*sin(t*sp*2.1+ph*2.);
      vec2 d=vec2(.030*sway+.050*up*sin(t*sp+ph+.6)+leg*dx*.32*sin(t*sp*1.6+ph), -.030*up*abs(sin(t*sp*1.6+ph)));
      q+=a*a*d*go*k.z;W+=a;
    }
    if(W>0.)uv-=q/max(W,.35)*vec2(1./asp,1.);
  }
#endif
  vec3 c=texture2D(tex,uv).rgb;
  float cloud=sin(s.x*1.7-t*.11+sin(s.y*2.3+t*.05))*sin(s.x*.8+s.y*1.1-t*.07);
  c*=1.+.07*cloud;
  gl_FragColor=vec4(c,1.);
}`;
  const all=[];
  let px=0,py=0,sx=0,sy=0,raf=0,last=0;
  addEventListener('pointermove',e=>{if(e.pointerType==='mouse'){px=e.clientX/innerWidth*2-1;py=e.clientY/innerHeight*2-1}},{passive:true});

  function make(img){
    const cv=document.createElement('canvas');cv.setAttribute('aria-hidden','true');cv.className='live';
    const gl=cv.getContext('webgl',{alpha:false,antialias:false,powerPreference:'low-power'});
    if(!gl)return;
    const sh=(k,src)=>{const s=gl.createShader(k);gl.shaderSource(s,src);gl.compileShader(s);return s};
    const pe=(img.dataset.people||'').split(';').filter(s=>s.trim()).slice(0,30).map(s=>s.split(',').map(Number));
    const pr=gl.createProgram();gl.attachShader(pr,sh(gl.VERTEX_SHADER,VS));gl.attachShader(pr,sh(gl.FRAGMENT_SHADER,'#define NP '+pe.length+'\n'+FS));gl.linkProgram(pr);
    if(!gl.getProgramParameter(pr,gl.LINK_STATUS)){console.warn('livephoto',gl.getProgramInfoLog(pr));return}
    gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
    const loc=gl.getAttribLocation(pr,'p');gl.enableVertexAttribArray(loc);gl.vertexAttribPointer(loc,2,gl.FLOAT,false,0,0);
    gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
    for(const [k,x] of [[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE],[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR]])gl.texParameteri(gl.TEXTURE_2D,k,x);
    try{gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,img)}catch(e){return}   // file:// 開啟時瀏覽器不准讀圖
    const u=n=>gl.getUniformLocation(pr,n), ia=img.naturalWidth/img.naturalHeight;
    const W=new Float32Array(16).fill(1), A=new Float32Array(4);
    (img.dataset.wind||'').split(';').filter(s=>s.trim()).slice(0,4).forEach((s,i)=>{const n=s.split(',').map(Number);W.set(n.slice(0,4),i*4);A[i]=n[4]||1});
    gl.uniform4fv(u('w'),W);gl.uniform1fv(u('amp'),A);gl.uniform1f(u('asp'),ia);
    gl.uniform2fv(u('foc'),(img.dataset.focus||'.5,.5').split(',').map(Number));
    if(pe.length){gl.uniform3fv(u('pp'),new Float32Array(pe.flat()));
      gl.uniform2f(u('band'),Math.min(...pe.map(k=>k[1]-k[2]*1.35)),Math.max(...pe.map(k=>k[1]+k[2]*.25)))}
    const U={t:u('t'),cov:u('cov'),ptr:u('ptr')}, o={on:false,img};
    const size=()=>{
      const w=img.offsetWidth,h=img.offsetHeight,d=Math.min(devicePixelRatio||1,1.5);if(!w||!h)return;
      cv.width=Math.round(w*d);cv.height=Math.round(h*d);gl.viewport(0,0,cv.width,cv.height);
      const a=w/h;gl.uniform2f(U.cov,Math.min(1,a/ia),Math.min(1,ia/a));
    };
    o.draw=t=>{gl.uniform1f(U.t,t);gl.uniform2f(U.ptr,sx,sy);gl.drawArrays(gl.TRIANGLES,0,3)};
    cv.addEventListener('webglcontextlost',()=>{o.dead=true;cv.remove()});
    img.after(cv);size();new ResizeObserver(size).observe(img);
    new IntersectionObserver(es=>{o.on=es[es.length-1].isIntersecting;if(o.on&&!raf)raf=requestAnimationFrame(loop)}).observe(img);
    all.push(o);
  }
  /* 約 30fps，只畫看得到的照片；被淡出的（data-hide）不畫，省電 */
  function loop(now){
    raf=0;
    const live=all.filter(o=>o.on&&!o.dead);if(!live.length)return;
    raf=requestAnimationFrame(loop);
    if(now-last<32)return;last=now;
    sx+=(px-sx)*.05;sy+=(py-sy)*.05;
    live.forEach(o=>{if(!o.img.closest('[data-hide]'))o.draw(now/1000)});
  }
  document.querySelectorAll('img[data-live]').forEach(i=>{
    const go=()=>{if(i.naturalWidth)make(i)};
    if(i.complete)go();else i.addEventListener('load',go,{once:true});
  });
})();
