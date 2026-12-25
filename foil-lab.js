/* Header foil lab: 12 materials to compare on the real header. Test branch only; opens with ?foillab in the address.
   Nothing here replaces the header effect: "Current" in the panel shows that one.
   Every material is a surface (small slopes + fine grooves or a thin film) lit by the same light, so colour appears only
   where the angle is right, the way it does on foil board. */
(function(){
  const name = document.getElementById('heroName'), hero = document.getElementById('hero'); if (!name || !hero) return;
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches, touch = !matchMedia('(hover:hover)').matches;

  // ------------------------------------------------------------------ shared light and optics
  const HEAD = `precision highp float; varying vec2 v; uniform sampler2D uMask, uDist; uniform vec2 uSize, uTilt; uniform vec3 uL; uniform vec4 uFxA, uFxB, uKoi;
  uniform float uT, uW, uSweep, uPaper, uUnit;
  #define IRI uFxA.x
  #define SWEEP uFxA.y
  #define CHROMA uFxA.z
  #define DEPTH uFxA.w
  #define EDGE uFxB.x
  #define FLECK uFxB.y
  #define EMB uFxB.z
  float h1(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
  vec2 h2(vec2 p){ float n=h1(p); return vec2(n,h1(p+n*17.3+3.1)); }
  float ns(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y); }
  float fb(vec2 p){ return ns(p)*.55+ns(p*2.03+7.7)*.28+ns(p*4.1+3.3)*.17; }
  mat2 rot(float a){ float c=cos(a),s=sin(a); return mat2(c,-s,s,c); }
  // the colour of one wavelength (nm), then light split by fine grooves: t = direction across the grooves, d = their spacing
  vec3 bmp(vec3 x, vec3 y){ return clamp(1.-x*x-y,0.,1.); }
  vec3 wave(float w){ float x=(w-400.)/300.; if(x<0.||x>1.) return vec3(0.);
    return bmp(vec3(3.545,2.932,2.417)*(x-vec3(.695,.492,.277)),vec3(.023,.151,.525))+bmp(vec3(3.903,3.212,3.963)*(x-vec3(.117,.867,.660)),vec3(.848,.884,.735)); }
  vec3 grate(vec2 t, vec2 lv, float d){ float u=abs(dot(t,lv))*d; vec3 c=wave(u)+wave(u*.5)*.8+wave(u*.3333)*.5; float l=dot(c,vec3(.3,.59,.11)); return mix(vec3(l),c,.80)*IRI; }
  // a clear film (nm thick) over metal: soap bubble, oil and anodised colours
  vec3 film(float d, float ct){ return .5-.5*cos(12.566*1.45*d*ct/vec3(640.,540.,455.)); }
  // the room it reflects: a soft studio with one big soft box, one strip and a dim floor. It moves with the light
  float room(vec2 r){ float b=dot(r-uL.xy*.62,vec2(.42,.91)); return .30+.10*smoothstep(.5,-.5,r.y)+.80*exp(-b*b*34.)+.30*exp(-(b-.36)*(b-.36)*160.)+.20*exp(-(b+.44)*(b+.44)*60.); }
  vec3 room3(vec2 r, float k){ vec2 o=vec2(.42,.91)*.045*CHROMA*k; return vec3(room(r+o),room(r),room(r-o)); }
  // shards: x = random per shard, y = distance to its edge, zw = where we are inside it
  vec4 shard(vec2 p, float split){ vec2 id=floor(p),f=fract(p),b=vec2(0.),at=vec2(0.); float a=9.,c=9.;
    for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec2 o=vec2(float(x),float(y)),q=o+h2(id+o)-f; float d=dot(q,q); if(d<a){ c=a;a=d;b=id+o;at=q; } else if(d<c) c=d; }
    float w=h1(b+8.8)*6.283,cut=dot(at,vec2(cos(w),sin(w)))-.05,e=sqrt(c)-sqrt(a); if(split>.5) e=min(e,abs(cut)*1.4);
    return vec4(fract(h1(b+2.3)+(split>.5&&cut>0.?.39:0.)),e,at); }
  struct S{ vec2 p,q; vec3 N,V,L,H; vec2 lv; float edge; };
  float spec(vec3 N, vec3 H, float g){ return pow(max(dot(N,H),0.),g); }
  `;
  const TAIL = `
  void main(){
    vec4 mk=texture2D(uMask,v); float m=mk.a; if(m<.004||uW<.002){ gl_FragColor=vec4(0.); return; } float full=mk.g/m;
    vec2 px=v*uSize; S s; s.q=(px-uSize*.5)/uSize.x; s.p=px/uUnit;
    // raised edge of each letter, from the distance to its outline
    vec2 e=vec2(1.3)/uSize; float d0=texture2D(uDist,v).r; vec2 g=vec2(texture2D(uDist,v+vec2(e.x,0.)).r-texture2D(uDist,v-vec2(e.x,0.)).r,texture2D(uDist,v+vec2(0.,e.y)).r-texture2D(uDist,v-vec2(0.,e.y)).r);
    float gl=length(g); s.edge=1.-smoothstep(.0,.42,d0); vec2 bev=gl>.001?-g/gl*s.edge*s.edge*.46*EMB*smoothstep(0.,.05,gl):vec2(0.);
    s.V=normalize(vec3(-s.q*.55+uTilt,1.)); s.L=normalize(vec3(uL.xy-s.q,uL.z)); s.H=normalize(s.L+s.V); s.lv=s.L.xy+s.V.xy; s.N=vec3(bev,1.);
    vec3 c=mat(s); vec3 N=normalize(s.N);
    // light that is the same for every material: a slow soft sweep, brighter grazing edges, fine flecks, and the koi passing underneath
    float a=dot(s.q,vec2(.90,.43)), near=exp(-dot(uL.xy-s.q,uL.xy-s.q)*9.);
    float sw=exp(-pow((a-uSweep+N.x*.10)*8.,2.))*SWEEP; c*=1.+.42*sw; c+=vec3(.95,.97,1.)*sw*.10;
    float rim=pow(1.-clamp(N.z,0.,1.),1.5)*EDGE; c+=vec3(.96,.98,1.)*rim*room(reflect(-s.V,N).xy)*.85;
    if(FLECK>.01){ vec2 id=floor(s.p*1.25); vec2 r=h2(id)-.5; float f=pow(max(dot(normalize(vec3(r*.9,1.)),s.H),0.),420.); c+=(vec3(1.)+grate(normalize(r+.001),s.lv,1500.)*.6)*f*.55*FLECK; }
    c+=c*(.45*exp(-dot(s.q-uKoi.xy,s.q-uKoi.xy)*150.)*step(-5.,uKoi.x)+.45*exp(-dot(s.q-uKoi.zw,s.q-uKoi.zw)*150.)*step(-5.,uKoi.z));
    c*=.94+.16*near;
    // soft shoulder, then keep the name readable: never too dark on black, never too pale on paper
    c=(1.-exp(-c*1.50))*1.07; float l=dot(c,vec3(.3,.59,.11));
    vec3 dk=c+max(0.,.47-l)*vec3(.92,.97,1.05)*.85; vec3 lt=c*c*.62; float ll=dot(lt,vec3(.3,.59,.11)); lt*=min(1.,.40/max(ll,.01)*.55+.45); lt*=1.-.35*s.edge;
    c=mix(dk,lt,uPaper); float cl=dot(c,vec3(.3,.59,.11)); vec3 cn=mix(mix(vec3(cl),c,.45),vec3(.95,.95,.94),.72); c=mix(mix(cn,c,uPaper),c,full);
    gl_FragColor=vec4(clamp(c,0.,1.)*m,m)*uW; }`;

  // ------------------------------------------------------------------ the 12 materials
  const M = [
  { n:'Shattered prism', s:'Crystal foil', f:`vec3 mat(inout S s){
      vec4 a=shard(rot(.5)*s.p/vec2(46.,30.),1.); float an=a.x*6.283; vec2 k=vec2(cos(an),sin(an));
      vec2 p2=s.p+(s.V.xy+k*.12)*26.*DEPTH; vec4 b=shard(rot(-.7)*p2/vec2(19.,27.)+4.,1.); float bn=b.x*6.283; vec2 kb=vec2(cos(bn),sin(bn));
      float lip=1.-smoothstep(0.,.13,a.y); s.N.xy+=k*(.24+.16*lip)+kb*.07;
      vec3 N=normalize(s.N); vec2 r=reflect(-s.V,N).xy; vec3 c=room3(r,1.6)*vec3(.93,.97,1.02)+.12;
      float face=.5+.5*dot(k,normalize(s.lv+.001)); c+=grate(k,s.lv+N.xy*.5,1500.)*(.30+.25*face)+grate(kb,s.lv,1150.)*.14;
      c+=vec3(1.)*(1.-smoothstep(0.,.035,a.y))*.34+vec3(.9,.95,1.)*(1.-smoothstep(0.,.05,b.y))*.07; c+=spec(N,s.H,70.)*.55; return c; }` },
  { n:'Galaxy', s:'Cosmic holographic foil', f:`vec3 mat(inout S s){
      vec2 w=vec2(fb(s.p/95.+uT*.006),fb(s.p/95.+9.-uT*.005)); float neb=fb(s.p/62.+w*1.7), an=neb*7.+w.x*3.; vec2 k=vec2(cos(an),sin(an));
      vec3 N=normalize(s.N+vec3((w-.5)*.22,0.)); vec2 r=reflect(-s.V,N).xy; vec3 c=room3(r,.6)*vec3(.74,.80,.94)*.78+.20; c*=.60+.95*smoothstep(.36,.64,neb);
      c+=grate(k,s.lv+k*.16,1450.)*.55*smoothstep(.40,.60,neb);
      for(int i=0;i<3;i++){ float fi=float(i), z=i==0?7.:(i==1?15.:34.); vec2 p=s.p+s.V.xy*(fi*9.+3.)*DEPTH+fi*31.; vec2 id=floor(p/z), h=h2(id+fi*7.); vec2 f=fract(p/z)-.5-(h-.5)*.62;
        float rad=.13+.17*h1(id+2.2)-.025*fi, dd=length(f), disc=smoothstep(rad,rad-.07,dd), ha=h1(id+5.5)*6.283; vec2 t=vec2(cos(ha),sin(ha)); float on=step(.38,h1(id+8.1));
        float g=.22+.78*pow(.5+.5*cos(dot(t,s.lv)*8.+h.x*6.283),4.); c=mix(c,vec3(.86,.91,.98)*(.60+.9*g)+grate(t,s.lv+t*.22,1500.)*1.0,disc*on*(.45+.55*g));
        if(i==2) c+=vec3(1.)*on*g*.55*exp(-abs(f.x*f.y)*420.)*smoothstep(.46,.0,dd); }
      return c; }` },
  { n:'Brushed chrome', s:'Metallic silver', f:`vec3 mat(inout S s){
      float a=ns(vec2(s.p.x*.012,s.p.y*1.7)), b=ns(vec2(s.p.x*.035+9.,s.p.y*3.3)), g=(a*.6+b*.4)-.5; s.N.y+=g*.20; s.N.x+=(ns(vec2(s.p.x*.05,s.p.y*2.2))-.5)*.05;
      vec3 N=normalize(s.N); vec2 r=reflect(-s.V,N).xy; vec3 c=room3(vec2(r.x*.55,r.y),.22); c=c*vec3(.97,.99,1.02)*.84+.09;
      float dx=dot(N.xy-s.H.xy,vec2(1.,0.)), dy=dot(N.xy-s.H.xy,vec2(0.,1.)); c+=exp(-(dx*dx*5.+dy*dy*140.))*.42; c*=.95+.16*g; return c; }` },
  { n:'Cubic diamond', s:'Geometric foil', f:`vec3 mat(inout S s){
      vec2 p=(s.p+s.V.xy*5.*DEPTH)/21., sz=vec2(1.,1.7320508); vec4 hc=floor(vec4(p,p-vec2(.5,1.))/sz.xyxy)+.5; vec4 h=vec4(p-hc.xy*sz,p-(hc.zw+.5)*sz); bool n=dot(h.xy,h.xy)<dot(h.zw,h.zw); vec2 f=n?h.xy:h.zw, id=n?hc.xy:hc.zw+9.;
      float an=mod(atan(f.y,f.x)-1.5708,6.28318), k=floor(an/2.0944), mid=1.5708+(k+.5)*2.0944; vec2 dir=vec2(cos(mid),sin(mid));
      float st=mod(an,2.0944), rr=length(f), in1=min(st,2.0944-st)*rr, hx=.5-max(abs(f.x),dot(abs(f),vec2(.5,.8660254))), e=min(in1,hx);
      s.N.xy+=dir*(.30+.05*(h1(id)-.5)); vec3 N=normalize(s.N); vec2 r=reflect(-s.V,N).xy;
      vec3 c=room3(r,1.)*vec3(.96,.98,1.02)+.13; c+=grate(rot(.5)*dir,s.lv+N.xy*.35,1350.)*.36; c+=(1.-smoothstep(.0,.045,e))*vec3(.9,.95,1.)*.26; c+=spec(N,s.H,46.)*.35; c*=.94+.12*smoothstep(0.,.5,rr); return c; }` },
  { n:'Radial diffraction', s:'Concentric grooves', f:`vec3 mat(inout S s){
      vec2 d=s.p-(uSize*.5/uUnit)-vec2(0.,uSize.y/uUnit*.10); float r0=length(d); vec2 t=d/max(r0,.001), tg=vec2(-t.y,t.x); float gr=sin(r0*1.35), zone=.5+.5*sin(r0*.052);
      s.N.xy+=t*gr*.10; vec3 N=normalize(s.N); vec2 r=reflect(-s.V,N).xy; vec3 c=room3(r,.5)*vec3(.95,.98,1.02)+.12;
      c+=grate(t,s.lv,1250.+260.*zone)*(.42+.12*gr); float fan=dot(tg,s.H.xy); c+=vec3(1.)*exp(-fan*fan*160.)*.42*(.8+.2*gr); c*=.95+.08*gr; c-=.05*smoothstep(.93,1.,sin(r0*.16)); return c; }` },
  { n:'Mother-of-pearl', s:'Opalescent foil', f:`vec3 mat(inout S s){
      vec2 p=s.p/vec2(120.,74.), w=vec2(fb(p+uT*.004),fb(p+5.2)); float t=fb(p*1.3+w*2.1), ln=sin((t*11.+w.y*3.)*6.283);
      vec2 gd=vec2(fb(p*1.3+w*2.1+vec2(.06,0.))-t,fb(p*1.3+w*2.1+vec2(0.,.06))-t); s.N.xy+=gd*2.1+gd*ln*.7; vec3 N=normalize(s.N);
      float ct=max(dot(N,s.H),0.); vec3 fl=film(235.+230.*t+14.*ln,ct*ct*.55+.45*max(dot(N,s.V),0.)); vec3 c=mix(vec3(.95,.935,.91),vec3(.60)+mix(vec3(dot(fl,vec3(.3,.59,.11))),fl,.72)*vec3(.46,.44,.52),.56*IRI);
      vec2 r=reflect(-s.V,N).xy; c*=.60+.52*room(r*.7); c+=spec(N,s.H,24.)*.13; c+=ln*.018; return c; }` },
  { n:'Cracked ice', s:'Holographic foil', f:`vec3 mat(inout S s){
      vec2 p=rot(.35)*s.p; vec4 a=shard(p/vec2(10.,27.),1.); float an=a.x*6.283; vec2 k=vec2(cos(an),sin(an)); s.N.xy+=k*.10; vec3 N=normalize(s.N); vec2 r=reflect(-s.V,N).xy;
      float on=pow(.5+.5*dot(k,normalize(s.lv+vec2(.02))),2.); vec3 c=room3(r,.6)*vec3(.94,.98,1.03)*(.80+.34*on)+.12;
      c+=grate(k,s.lv+k*.10,1450.)*(.26+.72*on); c+=on*spec(N,s.H,30.)*.22;
      float cr=abs(fb(s.p/72.+3.)-.5); c+=vec3(1.)*(1.-smoothstep(.0,.05,a.y))*.10+vec3(.95,.98,1.)*(1.-smoothstep(.002,.010,cr))*.42; return c; }` },
  { n:'Micro-glitter', s:'Fine metallic sparkle', f:`vec3 mat(inout S s){
      vec3 N0=normalize(s.N); vec3 c=vec3(room(reflect(-s.V,N0).xy*.6))*.50+.30; c*=vec3(.97,.98,1.01);
      for(int i=0;i<2;i++){ float z=i==0?2.1:3.7; vec2 p=(rot(float(i)*.6+.2)*(s.p+s.V.xy*float(i)*4.*DEPTH))/z, id=floor(p), h=h2(id+float(i)*13.); vec2 f=fract(p)-.5; float ed=smoothstep(.5,.36,max(abs(f.x),abs(f.y)));
        vec3 n=normalize(vec3((h-.5)*.62,1.)+vec3(s.N.xy,0.)); float b=pow(max(dot(n,s.H),0.),130.), am=dot(n.xy,normalize(s.lv+.001)); vec2 t=normalize(h-.5+.001);
        float hot=step(.86,h1(id+21.+float(i))); c+=ed*(am*.42+vec3(1.)*b*.60+grate(t,s.lv+t*.20,1450.)*(.06+.95*hot)); }
      return c; }` },
  { n:'Oil slick', s:'Interference metal', f:`vec3 mat(inout S s){
      vec2 p=s.p/vec2(170.,95.); float tt=uT*.010; vec2 w=vec2(fb(p*1.2+tt),fb(p*1.2+4.-tt)); vec2 w2=vec2(fb(p+w*1.9+1.7),fb(p+w*1.9+8.3)); float t=fb(p*1.1+w2*2.2); vec2 g=w2-.5;
      s.N.xy+=g*.42; vec3 N=normalize(s.N); float ct=.35+.65*max(dot(N,s.V),0.)*max(dot(N,s.L),.2); vec3 fl=film(120.+270.*t,ct); float l=dot(fl,vec3(.3,.59,.11)); fl=mix(vec3(l),fl,.58);
      vec2 r=reflect(-s.V,N).xy; vec3 e=room3(r*1.15,1.); vec3 c=mix(vec3(.55,.56,.60),fl*.86+.14,.88*IRI)*(.44+.86*e); c+=spec(N,s.H,90.)*.40+pow(e,vec3(4.))*.16; return c; }` },
  { n:'Lenticular', s:'Optical lines', f:`vec3 mat(inout S s){
      float z=6.2, x=s.p.x/z, id=floor(x), f=fract(x)-.5; s.N.x+=f*1.15; vec3 N=normalize(s.N); vec2 c0=vec2((id+.5)*z,s.p.y);
      float look=f*.9+(s.V.x+uL.x*.8)*1.5; vec2 q=c0/90.; float A=.5+.5*sin((q.x*.9+q.y*1.5)*3.1), B=.5+.5*sin((q.x*.9-q.y*1.5)*3.1+1.); float fr=fract(look*.75+.25), k=smoothstep(.30,.42,fr)*smoothstep(.98,.86,fr);
      vec3 a=mix(vec3(.56,.60,.68),vec3(.96,.97,.98),smoothstep(.3,.7,A)), b=mix(vec3(.62,.66,.76),vec3(.98,.95,.90),smoothstep(.3,.7,B)); b=mix(b,b*(.55+film(330.+110.*B,1.)*.75),.55*IRI);
      vec3 c=mix(a,b,k); vec2 r=reflect(-s.V,N).xy; c*=.66+.52*room(r*.55); c+=room3(r,1.4)*.10; c+=spec(N,normalize(s.H*vec3(1.,.35,1.)),60.)*.34; c*=1.-.22*smoothstep(.36,.5,abs(f)); return c; }` },
  { n:'Anodized titanium', s:'Heat-colored metal', f:`vec3 mat(inout S s){
      float g=ns(vec2(s.p.x*.03,s.p.y*2.1))*.6+ns(vec2(s.p.x*.09+4.,s.p.y*3.7))*.4-.5; s.N.y+=g*.13; vec3 N=normalize(s.N);
      float x=s.q.x+.5, t=x*.92+s.q.y*.55+(fb(s.p/150.)-.5)*.34+uTilt.x*.35+.05*sin(uT*.07); float ct=.55+.45*max(dot(N,s.H),0.);
      vec3 fl=film(122.+120.*t,ct); float l=dot(fl,vec3(.3,.59,.11)); fl=mix(vec3(l),fl,.64*IRI); vec2 r=reflect(-s.V,N).xy;
      float dy=N.y-s.H.y, dx=N.x-s.H.x; vec3 c=(fl*.92+.20)*(.66+.74*room(vec2(r.x*.5,r.y))); c+=exp(-(dx*dx*4.+dy*dy*60.))*(.10+fl*.22); c*=.97+.14*g; return c; }` },
  { n:'Embossed clear', s:'Spot UV', f:`float scale(vec2 p, out vec2 dir){ vec2 u=p; float row=floor(u.y/.5); for(int j=0;j<4;j++){ float rw=row+2.-float(j), cy=rw*.5, ox=mod(rw,2.); float cx=(floor((u.x-ox)/2.)*2.+1.)+ox; vec2 d=vec2(u.x-cx,u.y-cy); float r=length(d); if(r<1.&&d.y<=0.){ dir=d/max(r,.001); return r; } } dir=vec2(0.); return 1.; }
    vec3 mat(inout S s){ vec2 dir; float r=scale((s.p)/15.5,dir); float ring=cos(r*18.85); float up=smoothstep(-.25,.35,ring), sl=smoothstep(.75,.0,abs(ring-.05));
      vec3 N0=normalize(s.N); float grain=h1(floor(s.p*1.6)); vec3 base=vec3(1.0,.995,.98)*(.90+.14*max(dot(N0,s.L),0.))+(grain-.5)*.025;
      vec2 d2; float r2=scale((s.p+s.L.xy*3.2*DEPTH)/15.5,d2); float sh=smoothstep(-.25,.35,cos(r2*18.85))*(1.-up); base*=1.-.13*sh;
      s.N.xy+=dir*sin(r*18.85)*.34*sl; vec3 N=normalize(s.N); vec2 rf=reflect(-s.V,N).xy; vec3 e=room3(rf*1.1,1.1); vec3 clr=base*.88+e*e*.42+spec(N,s.H,120.)*.60;
      clr+=(film(420.,max(dot(N,s.V),0.))-.5)*.05*IRI; return mix(base,clr,max(up,sl*.8)); }` }
  ];

  // ------------------------------------------------------------------ drawing
  const cv = document.createElement('canvas'); cv.className = 'fl-cv'; cv.setAttribute('aria-hidden', 'true');
  const gl = cv.getContext('webgl', { alpha:true, premultipliedAlpha:true, antialias:false, powerPreference:'low-power' });
  const U = ['uMask','uDist','uSize','uTilt','uL','uFxA','uFxB','uKoi','uT','uW','uSweep','uPaper','uUnit'], progs = []; let vs, tex, W = 0, H = 0, R = 1; const PAD = 10;
  const mkSh = (t, src) => { const x = gl.createShader(t); gl.shaderSource(x, src); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) console.error('foil lab:', gl.getShaderInfoLog(x)); return x; };
  function prog(i){ if (progs[i]) return progs[i]; const p = gl.createProgram(); gl.attachShader(p, vs); gl.attachShader(p, mkSh(gl.FRAGMENT_SHADER, HEAD + M[i].f + TAIL)); gl.bindAttribLocation(p, 0, 'p'); gl.linkProgram(p);
    const u = {}; U.forEach(n => { u[n] = gl.getUniformLocation(p, n); }); return (progs[i] = { p, u }); }
  function init(){ vs = mkSh(gl.VERTEX_SHADER, 'attribute vec2 p; varying vec2 v; void main(){ v=vec2(p.x*.5+.5,.5-p.y*.5); gl_Position=vec4(p,0.,1.); }');
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,1,-1,-1,1,1,1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    tex = [0, 1].map(i => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]].forEach(a => gl.texParameteri(gl.TEXTURE_2D, a[0], a[1])); return t; });
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.clearColor(0, 0, 0, 0); }
  // distance from every point inside a letter to its outline (exact, in two passes)
  function dist(a, w, h){ const INF = 1e9, f = new Float32Array(w * h), n = Math.max(w, h), v = new Int32Array(n), z = new Float32Array(n + 1), g = new Float32Array(n), d = new Float32Array(n);
    for (let i = 0; i < f.length; i++) { const al = a[i * 4 + 3] / 255; f[i] = al < .02 ? 0 : al < .98 ? al * al : INF; }
    const pass = (len, get, put) => { for (let q = 0; q < len; q++) g[q] = get(q); let k = 0; v[0] = 0; z[0] = -INF; z[1] = INF;
      for (let q = 1; q < len; q++) { let s = ((g[q] + q * q) - (g[v[k]] + v[k] * v[k])) / (2 * q - 2 * v[k]); while (s <= z[k]) { k--; s = ((g[q] + q * q) - (g[v[k]] + v[k] * v[k])) / (2 * q - 2 * v[k]); } k++; v[k] = q; z[k] = s; z[k + 1] = INF; }
      k = 0; for (let q = 0; q < len; q++) { while (z[k + 1] < q) k++; d[q] = (q - v[k]) * (q - v[k]) + g[v[k]]; } for (let q = 0; q < len; q++) put(q, d[q]); };
    for (let x = 0; x < w; x++) pass(h, q => f[q * w + x], (q, r) => { f[q * w + x] = r; }); for (let y = 0; y < h; y++) pass(w, q => f[y * w + q], (q, r) => { f[y * w + q] = r; }); return f; }
  function trace(){ const box = name.getBoundingClientRect(); if (!box.width) return false; R = Math.min(devicePixelRatio || 1, 2); W = box.width + PAD * 2; H = box.height + PAD * 2; cv.style.cssText = `left:${-PAD}px;top:${-PAD}px;width:${W}px;height:${H}px`;
    const mk = document.createElement('canvas'); mk.width = Math.round(W * R); mk.height = Math.round(H * R); const x = mk.getContext('2d', { willReadFrequently:true }); x.scale(R, R);
    name.querySelectorAll('.stack .line:first-child, .cn-base').forEach(el => { const st = getComputedStyle(el), node = el.firstChild, mark = document.createElement('span'); mark.style.cssText = 'display:inline-block;width:0;height:0;vertical-align:baseline'; el.appendChild(mark); const base = mark.getBoundingClientRect().bottom - box.top + PAD; mark.remove();
      x.font = `${st.fontStyle} ${st.fontWeight} ${st.fontSize} ${st.fontFamily}`; x.fillStyle = el.className === 'cn-base' ? '#f00' : '#fff';
      for (let i = 0; i < node.length; i++) { const g = document.createRange(); g.setStart(node, i); g.setEnd(node, i + 1); x.fillText(node.data[i], g.getBoundingClientRect().left - box.left + PAD, base); } });
    const w = mk.width, h = mk.height, D = dist(x.getImageData(0, 0, w, h).data, w, h), cap = Math.max(9, W / 800 * 15) * R, by = new Uint8Array(w * h); for (let i = 0; i < by.length; i++) by[i] = Math.min(1, Math.sqrt(D[i]) / cap) * 255;
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex[0]); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, mk); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, tex[1]); gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, w, h, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, by); return true; }

  // ------------------------------------------------------------------ light, time and state
  const FX = [['iri', 'Angle color'], ['sweep', 'Light sweep'], ['cursor', 'Follow cursor'], ['chroma', 'Lens fringe'], ['depth', 'Depth'], ['edge', 'Edge light'], ['fleck', 'Fine flecks'], ['emb', 'Raised edges']];
  const fx = { iri:1, sweep:1, cursor:1, chroma:1, depth:1, edge:1, fleck:0, emb:1 };
  const COMBOS = [   // recommended sets: which materials take turns, and the light that suits them
    { n:'A  Collector', list:[0, 4, 3], hold:12, fx:{} },
    { n:'B  Press room', list:[11, 2, 5], hold:14, fx:{ chroma:0 } },
    { n:'C  Heat and color', list:[10, 8, 9], hold:14, fx:{ chroma:0 } }];
  const st = { cur:-1, mix:new Float32Array(M.length), play:null, playAt:0, paper:0, freeze:null, compare:false, gone:0 };
  let lx = -.22, ly = -.12, tx = 0, ty = 0, near = 0, ex = -1e4, ey = -1e4, last = 0, t = 0, raf = 0, seen = true, koiAt = [-9, -9, -9, -9], cost = [];
  const ease = x => x * x * (3 - 2 * x), SW = 13;
  function light(dt, box){
    // with nobody there the light drifts in a slow loop (about 40 s); with a cursor it glides after it
    const on = fx.cursor && box && ex > -1e3, dx = on ? (ex - box.left - box.width / 2) / box.width : 0, dy = on ? (ey - box.top - box.height / 2) / box.width : 0;
    const want = on ? Math.max(0, Math.min(1, 1.5 - Math.max(Math.abs(dx) / .62, Math.abs(dy) / .34) * .8)) : 0; near += (want - near) * Math.min(1, .035 * dt);
    const ax = .30 * Math.sin(t * .157 - .8), ay = -.10 + .09 * Math.sin(t * .211), gx = ax + (dx - ax) * near, gy = ay + (dy - ay) * near, k = Math.min(1, .055 * dt);
    lx += (gx - lx) * k; ly += (gy - ly) * k; tx += (lx * .30 - tx) * k; ty += (ly * .30 - ty) * k; }
  const EYE = () => st.freeze || { lx, ly, tx, ty, t, sweep: -.8 + 1.6 * ease(Math.min(1, (t % SW) / 5.2)), sw: t % SW < 5.2 ? 1 : 0 };
  function paint(i, w, u0, wpx, hpx, paper, koi){ const { p, u } = prog(i), L = EYE(); gl.useProgram(p); gl.uniform1i(u.uMask, 0); gl.uniform1i(u.uDist, 1); gl.uniform2f(u.uSize, W, H); gl.uniform1f(u.uUnit, u0); gl.uniform2f(u.uTilt, L.tx, L.ty); gl.uniform3f(u.uL, L.lx, L.ly, .46);
    gl.uniform4f(u.uFxA, fx.iri, fx.sweep * L.sw, fx.chroma, fx.depth); gl.uniform4f(u.uFxB, fx.edge, fx.fleck, fx.emb, 0); gl.uniform4f(u.uKoi, koi[0], koi[1], koi[2], koi[3]); gl.uniform1f(u.uT, L.t); gl.uniform1f(u.uW, w); gl.uniform1f(u.uSweep, L.sweep); gl.uniform1f(u.uPaper, paper); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); }
  function size(w, h){ if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; } gl.viewport(0, 0, w, h); gl.clear(gl.COLOR_BUFFER_BIT); }
  const unit = () => Math.max(W / 800, .55), OFF = [-9, -9, -9, -9];
  function fish(box){ const p = window.nsHeroKoi; if (!p || !p.visible) return OFF; const o = p.origin(), r = p.koi.slice(0, 2).map(k => [(k.pts[5].x + o.x - box.left - box.width / 2) / W, (k.pts[5].y + o.y - box.top - box.height / 2) / W]); while (r.length < 2) r.push([-9, -9]); return r[0].concat(r[1]); }
  let cards = [], over = null, nF = 0;
  function frame(now){ raf = 0; if (document.hidden) { last = 0; return; } const dt = Math.min(6, last ? (now - last) / 16.7 : 1); if (last && now - last < (st.compare ? 30 : touch ? 30 : 15)) { raf = requestAnimationFrame(frame); return; } last = now; nF++; if (!still) t += dt * .0167;
    if (st.compare) { const c = over && over.getBoundingClientRect(); if (!still) light(dt, c); const u0 = unit();
      for (const k of cards) { if (!k.see) continue; const w = k.cv.width, h = k.cv.height; size(w, h); paint(k.i, 1, u0, w, h, st.paper, OFF); k.x.clearRect(0, 0, w, h); k.x.drawImage(cv, 0, 0); } }
    else if (st.cur >= 0 && seen) { const box = name.getBoundingClientRect(); if (!still) light(dt, box); koiAt = fish(box);
      if (st.play && !still && t - st.playAt > st.play.hold) { st.playAt = t; const l = st.play.list; go(l[(l.indexOf(st.cur) + 1) % l.length], true); }
      // crossfade: every material's share moves smoothly to its new value over about 3 seconds, and they always add up to one
      let sum = 0; for (let i = 0; i < M.length; i++) { const w = i === st.cur ? 1 : 0; st.mix[i] = still ? w : st.mix[i] + Math.sign(w - st.mix[i]) * Math.min(Math.abs(w - st.mix[i]), dt * .0056); sum += ease(st.mix[i]); }
      const a = performance.now(); size(Math.round(W * R), Math.round(H * R)); for (let i = 0; i < M.length; i++) if (st.mix[i] > .002) paint(i, ease(st.mix[i]) / sum, unit(), 0, 0, 0, koiAt); cost.push(performance.now() - a); if (cost.length > 60) cost.shift(); }
    if (!still && !st.freeze || st.dirty) { st.dirty = false; if (!still && !st.freeze) raf = requestAnimationFrame(frame); } }
  const kick = () => { if (!raf) { last = 0; raf = requestAnimationFrame(frame); } };

  // ------------------------------------------------------------------ panel
  const css = document.createElement('style'); css.textContent = `
  .fl-cv{ position:absolute; pointer-events:none; z-index:4; } .fl-on .name-foil{ visibility:hidden; } .fl-main .hero-name .line-holo, .fl-main .hero-name .line-sheen, .fl-main .hero-name .line-sweep, .fl-main .hero-name .cn-holo{ display:none; }
  .fl-ui{ position:fixed; left:16px; right:16px; bottom:16px; z-index:400; margin:0 auto; max-width:1120px; background:#141416; color:#f2f0ec; border:1px solid rgba(255,255,255,.14); border-radius:6px; font-family:'IBM Plex Mono',monospace; font-size:12px; line-height:1.35; }
  .fl-ui button, .fl-all button{ font:inherit; color:inherit; background:none; border:0; cursor:pointer; text-align:left; min-height:36px; padding:6px 10px; border-radius:4px; }
  .fl-ui button:focus-visible, .fl-all button:focus-visible{ outline:2px solid #fff; outline-offset:1px; }
  .fl-top{ display:flex; align-items:center; gap:4px; padding:8px 10px; flex-wrap:wrap; } .fl-top b{ font-weight:500; margin-right:auto; padding:0 8px; } .fl-top button{ border:1px solid rgba(255,255,255,.2); }
  .fl-mats{ display:grid; grid-template-columns:repeat(6,1fr); gap:2px; padding:0 10px 8px; } .fl-mats button{ opacity:.72; } .fl-mats i{ font-style:normal; opacity:.55; margin-right:6px; } .fl-ui [aria-pressed=true]{ background:#f2f0ec; color:#111; opacity:1; }
  .fl-mats{ padding-top:8px; border-top:1px solid rgba(255,255,255,.1); } .fl-row{ display:flex; flex-wrap:wrap; align-items:center; gap:2px; padding:6px 10px; border-top:1px solid rgba(255,255,255,.1); } .fl-row span{ opacity:.6; padding:0 8px; } .fl-row button{ opacity:.8; }
  .fl-ui.min .fl-mats, .fl-ui.min .fl-row{ display:none; }
  .fl-all{ position:fixed; inset:0; z-index:390; background:#0b0b0b; color:#f2f0ec; overflow-y:auto; padding:28px max(4vw,16px) 300px; font-family:'IBM Plex Mono',monospace; font-size:12px; } .fl-all.paper{ background:#f7f6f4; color:#111; } .fl-all[hidden]{ display:none; }
  .fl-grid{ display:grid; grid-template-columns:repeat(3,1fr); gap:44px 40px; max-width:1500px; margin:0 auto; } .fl-card{ display:block; width:100%; padding:0 !important; } .fl-card canvas{ display:block; width:100%; height:auto; } .fl-card .s{ display:block; text-align:center; font-family:'Inter',sans-serif; font-size:13px; margin:8px 0 14px; } .fl-card .t{ display:flex; gap:8px; border-top:1px solid rgba(128,128,128,.35); padding-top:8px; } .fl-card .t em{ font-style:normal; opacity:.6; margin-left:auto; }
  @media (max-width:1000px){ .fl-mats{ grid-template-columns:repeat(4,1fr); } .fl-grid{ grid-template-columns:1fr 1fr; } }
  @media (max-width:640px){ .fl-ui{ left:8px; right:8px; bottom:8px; font-size:11px; max-height:52vh; overflow-y:auto; } .fl-mats{ grid-template-columns:1fr 1fr; } .fl-grid{ grid-template-columns:1fr; gap:34px; } .fl-top b{ width:100%; } }`;
  const ui = document.createElement('div'), all = document.createElement('div'); let B = {};
  const btn = (label, on, parent, cls) => { const b = document.createElement('button'); b.type = 'button'; b.innerHTML = label; if (cls) b.className = cls; b.addEventListener('click', on); parent.appendChild(b); return b; };
  function go(i, keep){ if (!keep) st.play = null; st.cur = i; window.nsFoilHold = i >= 0; document.documentElement.classList.toggle('fl-on', i >= 0); document.documentElement.classList.toggle('fl-main', i >= 0); cv.style.visibility = i >= 0 ? '' : 'hidden'; if (i >= 0 && !st.mix.some(x => x > 0)) st.mix[i] = 1; if (i < 0) st.mix.fill(0); st.dirty = true; mark(); kick(); }
  function mark(){ B.mats.forEach((b, i) => b.setAttribute('aria-pressed', i === st.cur)); B.cur.setAttribute('aria-pressed', st.cur < 0); FX.forEach(([k], i) => B.fx[i].setAttribute('aria-pressed', !!fx[k])); B.tour.setAttribute('aria-pressed', !!st.play && !st.play.combo); B.combos.forEach((b, i) => b.setAttribute('aria-pressed', !!st.play && st.play.combo === COMBOS[i])); B.all.setAttribute('aria-pressed', st.compare); B.paper.hidden = !st.compare; B.paper.setAttribute('aria-pressed', !!st.paper);
    B.title.textContent = st.compare ? 'All 12, same light' : st.cur < 0 ? 'Current version' : String(st.cur + 1).padStart(2, '0') + '  ' + M[st.cur].n + ' · ' + M[st.cur].s; }
  function compare(on){ st.compare = on; all.hidden = !on; document.documentElement.style.overflow = on ? 'hidden' : ''; if (on) { st.play = null; fit(); } else if (st.cur < 0) go(-1, true); st.dirty = true; mark(); kick(); }
  function fit(){ const r = Math.min(devicePixelRatio || 1, touch ? 1.5 : 2); cards.forEach(k => { const w = k.cv.clientWidth || 400; k.cv.width = Math.round(w * r); k.cv.height = Math.round(w * r * H / W); }); }
  function combo(c){ Object.assign(fx, { iri:1, sweep:1, cursor:1, chroma:1, depth:1, edge:1, fleck:0, emb:1 }, c.fx); st.play = { list:c.list, hold:c.hold || 11, combo:c }; st.playAt = t; if (st.compare) compare(false); go(c.list[0], true); }
  function build(){ document.head.appendChild(css); ui.className = 'fl-ui'; ui.setAttribute('role', 'region'); ui.setAttribute('aria-label', 'Foil lab'); const top = document.createElement('div'); top.className = 'fl-top'; B.title = document.createElement('b'); top.appendChild(B.title); B.fps = document.createElement('span'); B.fps.style.cssText = 'opacity:.6;padding:0 8px;min-width:9ch'; top.appendChild(B.fps); setInterval(() => { B.fps.textContent = nF ? Math.round(nF / 1.5) + ' fps' : 'paused'; nF = 0; }, 1500);
    B.cur = btn('Current version', () => { if (st.compare) compare(false); go(-1); }, top); B.tour = btn('Play all', () => { if (st.compare) compare(false); st.play = { list:M.map((_, i) => i), hold:8 }; st.playAt = t; go(Math.max(0, st.cur), true); }, top); B.all = btn('Compare all', () => compare(!st.compare), top); B.paper = btn('On white', () => { st.paper = st.paper ? 0 : 1; all.classList.toggle('paper', !!st.paper); st.dirty = true; mark(); kick(); }, top); btn('Hide panel', e => { const m = ui.classList.toggle('min'); e.target.textContent = m ? 'Show panel' : 'Hide panel'; }, top);
    const g = document.createElement('div'); g.className = 'fl-mats'; B.mats = M.map((m, i) => btn('<i>' + String(i + 1).padStart(2, '0') + '</i>' + m.n, () => { if (st.compare) compare(false); go(i); }, g));
    const r = document.createElement('div'); r.className = 'fl-row'; r.innerHTML = '<span>Light</span>'; B.fx = FX.map(([k, l]) => btn(l, () => { fx[k] = fx[k] ? 0 : 1; st.dirty = true; mark(); kick(); }, r));
    const c = document.createElement('div'); c.className = 'fl-row'; c.innerHTML = '<span>Picks</span>'; B.combos = COMBOS.map(x => btn(x.n, () => combo(x), c)); ui.append(top, c, g, r); document.body.appendChild(ui);
    all.className = 'fl-all'; all.hidden = true; const gr = document.createElement('div'); gr.className = 'fl-grid'; M.forEach((m, i) => { const b = btn('<canvas></canvas><span class="s">Graphic Designer</span><span class="t">' + String(i + 1).padStart(2, '0') + ' ' + m.n + '<em>' + m.s + '</em></span>', () => { compare(false); go(i); }, gr, 'fl-card'); const k = { i, cv:b.querySelector('canvas'), see:true }; k.x = k.cv.getContext('2d'); cards.push(k); b.addEventListener('mouseenter', () => { over = k.cv; }); }); all.appendChild(gr); document.body.appendChild(all);
    const io = new IntersectionObserver(es => es.forEach(e => { const k = cards.find(c => c.cv === e.target); k.see = e.isIntersecting; }), { root:all, rootMargin:'80px' }); cards.forEach(k => io.observe(k.cv)); mark(); }
  function boot(){ if (!gl) { console.warn('foil lab: no WebGL here'); return; } init(); if (!trace()) return; build(); name.appendChild(cv);
    cv.addEventListener('webglcontextlost', () => go(-1)); new IntersectionObserver(es => { seen = es[es.length - 1].isIntersecting; }).observe(name);
    let w = 0; new ResizeObserver(() => { clearTimeout(w); w = setTimeout(() => { trace(); if (st.compare) fit(); st.dirty = true; kick(); }, 120); }).observe(name);
    if (!touch) { addEventListener('mousemove', e => { ex = e.clientX; ey = e.clientY; }, { passive:true }); document.addEventListener('mouseleave', () => { ex = ey = -1e4; }); }
    name.addEventListener('touchmove', e => { ex = e.touches[0].clientX; ey = e.touches[0].clientY; }, { passive:true }); name.addEventListener('touchend', () => { ex = ey = -1e4; }, { passive:true });
    addEventListener('keydown', e => { if (/input|textarea/i.test(e.target.tagName)) return; if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { if (!st.compare && !document.querySelector('.sc-pv')) go(((st.cur < 0 ? (e.key === 'ArrowRight' ? -1 : 0) : st.cur) + (e.key === 'ArrowRight' ? 1 : -1) + M.length) % M.length); } else if (e.key === 'Escape' && st.compare) compare(false); });
    document.addEventListener('visibilitychange', kick); go(0); let k = 1; const warm = () => { if (k < M.length) { prog(k++); setTimeout(warm, 180); } }; setTimeout(warm, 1500);
    window.foilLab = { go, compare, st, fx, combo, COMBOS, M, frame, cost, kick, set:o => { st.freeze = o; st.dirty = true; kick(); }, snap:(i) => { st.mix.fill(0); st.mix[i] = 1; go(i); } }; }
  (document.fonts && document.fonts.ready || Promise.resolve()).then(boot);
})();
