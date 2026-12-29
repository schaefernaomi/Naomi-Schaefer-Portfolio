// Draws the four foilboards as pictures (two light positions each) for the card case study page.
//   node tools/make_foilboards.js   then   python3 tools/make_case_card.py ... for the masks. Needs Playwright.
// a = light from one side, b = light from the other; the page fades between them, so the facets flash as the card tilts.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const FS = `precision highp float; varying vec2 v; uniform sampler2D uMap; uniform vec2 uTilt; uniform float uLook, uBlack, uBare, uTime;
      float hash(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
      // her holo colours in a loop: pink, violet, blue, aqua, pale gold, coral (no hard green)
      vec3 spec(float t){ t=fract(t)*6.; vec3 a=vec3(1.,.44,.85), b=vec3(.62,.52,1.), c=vec3(.40,.68,1.), d=vec3(.42,.88,.93), e=vec3(1.,.89,.47), f=vec3(1.,.60,.45);
        float k=smoothstep(0.,1.,fract(t)); return t<1.?mix(a,b,k):t<2.?mix(b,c,k):t<3.?mix(c,d,k):t<4.?mix(d,mix(e,vec3(1.),.15),k):t<5.?mix(e,f,k):mix(f,a,k); }
      vec4 flecks(vec2 uv, float n){
        vec2 g=uv*n, id=floor(g), f=fract(g)-.5; float a=hash(id), b=hash(id+7.13), c=hash(id+13.71);
        vec2 d=f-(vec2(b,c)-.5)*.5; float ang=a*6.28318;
        float face=pow(.5+.5*cos(dot(uTilt,vec2(cos(ang),sin(ang)))*9.+b*6.28318+uTime*.12),10.)*smoothstep(.36,.14,length(d));
        return vec4(mix(vec3(1.),spec(c+dot(uTilt,vec2(.4,.3))),.6),1.)*face; }
      // x = colour shift, y = shade, z = bright edge
      vec3 ice(vec2 p, float turn){ vec2 c=mat2(.93,-.37,.60,1.05)*p/25., id=floor(c), f=fract(c), best=vec2(0.), at=vec2(0.); float d1=9., d2=9.;
        for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ vec2 o=vec2(float(x),float(y)), q=o+vec2(hash(id+o),hash(id+o+4.7))-f; float d=dot(q,q); if(d<d1){ d2=d1; d1=d; best=id+o; at=q; } else if(d<d2) d2=d; }
        float w=hash(best+8.8)*6.283, cut=dot(at,vec2(cos(w),sin(w)))-.06, n=fract(hash(best+2.3)+(cut>0.?.37:0.)), e=min(sqrt(d2)-sqrt(d1),abs(cut)*1.3), face=.5+.5*cos(6.28318*(n+turn*1.2));
        return vec3((n-.5)*.62, face, 1.-smoothstep(.0,.05,e)); }
      vec3 prism(vec2 p, float turn){ vec2 c=mat2(.7071,-.7071,.7071,.7071)*p/19., id=floor(c), f=fract(c)-.5;
        float n=abs(f.x)>abs(f.y)?(f.x>0.?0.:.5):(f.y>0.?.25:.75), face=.5+.5*cos(6.28318*(n+turn*1.3+hash(id)*.12)), e=min(abs(abs(f.x)-abs(f.y)),.5-max(abs(f.x),abs(f.y)));
        return vec3(n*.36-.14, face, 1.-smoothstep(.0,.06,e)); }
      float at(vec2 o){ return texture2D(uMap,(clamp(v,.002,.998)+o)*.5).r; }
      void main(){
        float ink=mix(at(vec2(0.)),1.,uBare), white=mix(at(vec2(1.,0.)),at(vec2(0.,1.)),uBlack)*(1.-uBare), md=at(vec2(1.,1.))*(1.-uBare);
        float mr=(1.-clamp((white-.02)/.96,0.,1.))*(1.-md);
        vec2 q=(v-.5)*vec2(.733,1.), p=v*vec2(978.,1334.)/3.4;
        float ph=dot(q,vec2(1.,.6))*1.5+uTilt.x*.8-uTilt.y*.6+.05*sin(dot(q,vec2(-.6,1.))*9.+uTilt.x*2.);
        float b1=dot(q,vec2(.8,.6))-uTilt.x*.7+uTilt.y*.5, band=exp(-b1*b1*9.), turn=dot(uTilt,vec2(1.1,.8))+uTime*.012;
        // the board itself: silver that turns to colour, with bright and dark facets
        vec3 f; float roll=.5+.5*cos(b1*11.);
        if(uLook<.5) f=mix(vec3(.88),spec(ph),.66)*(.70+.36*roll);
        else if(uLook<1.5){ vec2 u=v*vec2(1.,1.364); vec4 k=clamp(flecks(u,95.)+flecks(u+3.7,57.)*.9,0.,1.); f=mix(vec3(.82),spec(ph),.48)*(.70+.20*roll); f=f*(1.-k.a)+k.rgb*1.08; }
        else { vec3 s=uLook<2.5?ice(p,turn):prism(p,turn); f=mix(vec3(.92),spec(ph+s.x),.62)*(1.12-.56*s.y)*(.88+.16*roll)+s.z*(.10+.22*band); }
        f=clamp(f+.10*band,0.,1.);
        // ink prints over it: light ink shows the board, black hides it
        float show=mix(.10,.88,smoothstep(.12,.55,ink)), a=mix(show*mr,1.,uBare);
        vec3 col=f*mix(min(1.,ink*1.12+.06),.90,uBare);
        float b2=dot(q,vec2(.75,.66))-uTilt.x*.8+uTilt.y*.6, broad=exp(-b2*b2*12.), sharp=exp(-b2*b2*160.);
        vec4 dc=vec4(clamp(.20*broad+.50*sharp,0.,.75))*md;
        gl_FragColor=dc+vec4(col*a,a)*(1.-dc.a);
      }`;
(async () => {
  const b = await chromium.launch(), p = await b.newPage();
  const out = await p.evaluate(async (FS) => {
    const c = document.createElement('canvas'); c.width = 734; c.height = 1001; const gl = c.getContext('webgl', { preserveDrawingBuffer:true });
    const sh = (t, x) => { const o = gl.createShader(t); gl.shaderSource(o, x); gl.compileShader(o); return o; }, pr = gl.createProgram();
    gl.attachShader(pr, sh(gl.VERTEX_SHADER, 'attribute vec2 p; varying vec2 v; void main(){ v=vec2(p.x*.5+.5,.5-p.y*.5); gl_Position=vec4(p,0.,1.); }')); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,1,-1,-1,1,1,1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(gl.getAttribLocation(pr, 'p'), 2, gl.FLOAT, false, 0, 0);
    gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([0,0,0,255]));
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    const U = n => gl.getUniformLocation(pr, n), r = {}; gl.uniform1f(U('uBare'), 1);
    ['rainbow', 'speckle', 'ice', 'prism'].forEach((k, i) => [[-.32, -.18], [.30, .20]].forEach((t, j) => { gl.uniform1f(U('uLook'), i); gl.uniform2f(U('uTilt'), ...t); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4); r[`board-${k}-${'ab'[j]}`] = c.toDataURL('image/webp', .72); }));
    return r;
  }, FS);
  for (const k in out) { const f = path.join(__dirname, '../assets/case-study', k + '.webp'), d = Buffer.from(out[k].split(',')[1], 'base64'); fs.writeFileSync(f, d); console.log(k, d.length >> 10, 'KB'); }
  await b.close();
})();
