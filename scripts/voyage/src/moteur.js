// Le dessin : une image de référence en 3D (couleur, forme, profondeur), puis des traits de crayon
// accrochés aux surfaces, sur un fond d'estompe et de papier blanc.
import * as T from 'three';
export { T };
const BRUIT = `
float h1(float n){return fract(sin(n*91.345)*47453.5453);}
float h2(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){return vn(p)*.55+vn(p*2.1+7.)*.3+vn(p*4.3+3.)*.15;}`;
const PEAU = `
#ifdef PEAU
in vec4 skinIndex;in vec4 skinWeight;uniform mat4 os[PEAU];
mat4 peau(){return os[int(skinIndex.x)]*skinWeight.x+os[int(skinIndex.y)]*skinWeight.y+os[int(skinIndex.z)]*skinWeight.z+os[int(skinIndex.w)]*skinWeight.w;}
#endif
uniform float temps;uniform float vent;
vec3 souffle(vec3 p,float k){float a=temps*1.1+p.x*.35+p.z*.27;return p+vec3(sin(a)+.5*sin(a*2.3+p.y),0.,cos(a*.8)*.4)*k*vent;}`;
export const commun = {
  temps: { value: 0 }, vent: { value: 1 }, soleil: { value: new T.Vector3(-.5, .8, .45).normalize() },
  ombreM: { value: new T.Matrix4() }, ombreT: { value: null }, brume: { value: new T.Vector3(40, 190, 1) },
  jour: { value: new T.Color(1.04, 1.02, .97) }, ombreC: { value: new T.Color(.56, .55, .74) }, papier: { value: new T.Color(1, 1, 1) },
  foyer: { value: new T.Vector3() }, sat: { value: .86 }, loin: { value: 1 }, nuit: { value: 0 },
};
const VS = `
in vec3 position;in vec3 normal;in vec4 color;uniform mat4 modelMatrix,viewMatrix,projectionMatrix;
${PEAU}
out vec3 vN,vW;out vec4 vC;out float vZ;
void main(){vec4 p=vec4(position,1.);vec3 n=normal;
#ifdef PEAU
mat4 m=peau();p=m*p;n=mat3(m)*n;
#endif
p=modelMatrix*p;n=normalize(mat3(modelMatrix)*n);p.xyz=souffle(p.xyz,max(0.,color.a-.5)*.24);
vec4 v=viewMatrix*p;vZ=-v.z;vN=n;vW=p.xyz;vC=color;gl_Position=projectionMatrix*v;}`;
const FS = `precision highp float;precision highp int;
in vec3 vN,vW;in vec4 vC;in float vZ;layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;
uniform vec3 soleil,jour,ombreC,papier,brume,foyer;uniform mat4 ombreM,viewMatrix;uniform sampler2D ombreT;uniform float ident,encre,nuit,plat,sat,loin;
${BRUIT}
float ombre(vec3 w,vec3 n){vec4 s=ombreM*vec4(w+n*.06,1.);vec3 q=s.xyz*.5+.5;if(q.x<.0||q.x>1.||q.y<0.||q.y>1.||q.z>1.)return 1.;float r=0.;for(int i=0;i<4;i++){vec2 d=vec2(float(i&1)-.5,float(i>>1)-.5)*1.6/1024.;r+=step(q.z-.0018,texture(ombreT,q.xy+d).r);}return r*.25;}
void main(){float nt=1.;if(encre<.995){nt=encre*1.25-fb(vW.xy*vec2(.5,.7)+vW.z*.31)*1.05;if(nt<0.)discard;nt=smoothstep(0.,.30,nt);}vec3 n=normalize(vN);if(!gl_FrontFacing)n=-n;
 float l=dot(n,soleil),s=ombre(vW,n);float k=smoothstep(-.45,.70,l)*mix(.40,1.,s);k=mix(k,.8,plat);k=mix(k,.80,smoothstep(12.*loin,110.*loin,vZ)*.74);
 vec3 c=mix(vC.rgb,vec3(1.),.15);float g=fb(vW.xz*.35+vW.y*.4)-.5;c*=1.+g*.22;
 vec3 clair=c*jour*1.10+.08,sombre;clair/=max(1.,max(clair.r,max(clair.g,clair.b)));clair=mix(clair,papier,.10);sombre=c*ombreC*.94;
 sombre=mix(sombre,ombreC*.62,.18);if(vC.a<.45)sombre=mix(sombre,c*vec3(.93,.80,.76),.72);
 vec3 r=mix(sombre,clair,k);r+=max(0.,n.y)*.03;
 r=mix(vec3(dot(r,vec3(.32,.5,.18))),r,sat);r=mix(r,papier,.05);
 float f=smoothstep(brume.x,brume.y,vZ)*brume.z;
 r=mix(r,mix(vec3(.74,.78,.89)*mix(vec3(1.),papier,.8),papier,smoothstep(.15,.95,f)),f);

#ifndef PEAU
 vec3 an=abs(n);vec2 hc=an.y>.62?vec2(vW.x,vW.z*.45):an.x>an.z?vec2(vW.z,vW.y):vec2(vW.x,vW.y);
 float px=max(length(fwidth(hc)),1e-5)*2.1;float lo=log2(px),li=floor(lo),lf=lo-li;float dk=clamp(length(r-papier)*1.15+.10,0.,1.);
 float ha=0.;for(int i=0;i<2;i++){float niv=li+float(i),e=exp2(niv),decal=mod(niv,2.)<.5?0.:17.;vec2 q=mat2(.61,-.79,.79,.61)*hc/e;q.x+=fb(q*.03+3.)*5.;float a=vn(vec2(q.x,q.y*.055)+decal)*.78+vn(vec2(q.x*2.1,q.y*.09)+9.+decal)*.22;float mixNiv=lf*lf*(3.-2.*lf);ha+=a*(i==0?1.-mixNiv:mixNiv);}
 float pg=smoothstep(.74-dk*.75,1.06-dk*.55,ha+.12);
 if(vC.a<.545)r=mix(mix(r,papier,.52),r*mix(vec3(1.),vec3(.86,.84,.90),dk),pg);
#endif
 r=mix(papier,r,nt);o0=vec4(r,(1.-f*f)*mix(.35,1.,nt));
 vec3 v=normalize(mat3(viewMatrix)*n);o1=vec4(v.xy,nt<.97||(vC.a>.545&&ident<.5)?-1.:ident,vZ);}`;
const FSO = `precision highp float;out vec4 o;void main(){o=vec4(1.);}`;
export function matiere(peau, ident = .2, o = {}) {
  const d = peau ? { PEAU: +peau === 1 ? 20 : +peau } : {};
  const u = { ...commun, ident: { value: ident }, encre: { value: 1 }, plat: { value: o.plat || 0 } };
  if (peau) u.os = { value: Array.from({ length: d.PEAU }, () => new T.Matrix4()) };
  const m = new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: VS, fragmentShader: FS, uniforms: u, defines: d, side: T.DoubleSide });
  m.ombre = new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: VS, fragmentShader: FSO, uniforms: u, defines: d, side: T.DoubleSide });
  return m;
}
// ---- Traits
const TV = `precision highp float;precision highp int;
in vec3 position;in vec3 iP;in vec3 iN;in vec4 iS;in float iV;uniform mat4 modelMatrix,viewMatrix,projectionMatrix;
${PEAU}
uniform sampler2D refT,geoT;uniform vec2 ecran;uniform float cran,echelle,pas,vie,force;uniform vec3 foyer,papier;
out vec2 vU;out vec4 vCo;out float vG;flat out float vId;flat out float vDz;
${BRUIT}
void main(){gl_Position=vec4(9.,9.,9.,1.);vId=0.;vDz=0.;vU=vec2(0.);vCo=vec4(0.);vG=0.;
 float s=iS.x,s2=h1(s*7.13+.3),s3=h1(s*3.71+.9),s4=h1(s*11.7+.1);
 if(s2>vie)return;
 vec4 p=vec4(iP,1.);vec3 n=iN;
#ifdef PEAU
 mat4 m=peau();p=m*p;n=mat3(m)*n;
#endif
 p=modelMatrix*p;n=normalize(mat3(modelMatrix)*n);p.xyz=souffle(p.xyz,max(0.,iV)*.24);
 vec4 v=viewMatrix*p;float z=-v.z;if(z<.3)return;vec4 q=projectionMatrix*v;vec2 a=q.xy/q.w;if(abs(a.x)>1.03||abs(a.y)>1.03)return;
 float kind=iS.w;vec3 vn=mat3(viewMatrix)*n;float face=dot(normalize(-v.xyz),vn);if(kind<.5&&face<-.02)return;float vis=kind<.5?smoothstep(-.02,.10,face):1.;
 vec2 uv=a*.5+.5;vec4 g=textureLod(geoT,uv,0.),c=textureLod(refT,uv,0.);
 float tol=.07+z*(kind>.5?.05:.018);if(g.w<=0.)return;
 vis*=1.-smoothstep(tol,tol*2.,z-g.w);
 if(kind<.5)vis*=1.-smoothstep(tol*3.,tol*5.,g.w-z);
 if(vis<=0.)return;
 float lu=dot(c.rgb,vec3(.3,.55,.15));float mx=max(c.r,max(c.g,c.b)),mn=min(c.r,min(c.g,c.b)),sat=mx-mn;
 float d=clamp(length(c.rgb-papier)*1.12+sat*.45,0.,1.)*c.a;
 // bords du dessin laissés au papier
 vec2 b=abs(a)*vec2(1.,.96);float bord=smoothstep(1.04,.66,max(b.x,b.y)+(fb(a*2.6+13.)-.5)*.5);
 d*=mix(.12,1.,bord);
 if(iV<-.05)d*=.42;float pc=s3;float presence=clamp(d*1.5+.12,0.,1.)*mix(.25,1.,bord);
 vis*=smoothstep(.015,.06,d)*smoothstep(pc-.09,pc+.09,presence);
 if(vis<.005)return;
 float ang=-.92+(s4-.5)*.42;
 if(kind>1.5&&kind<2.5)ang=1.57+(s4-.5)*.9;            // herbe
 if(kind>2.5)ang=(s4-.5)*.12;                           // eau
 if(kind>.5&&kind<1.5)ang=-.8+(s4-.5)*2.2;             // feuillage
 float px=echelle/z;
 float L=clamp(iS.y*px,3.2*pas,40.*pas)*(.6+.8*s2),W0=clamp(iS.z*px,.62*pas,2.9*pas)*(.75+.5*s4),W=max(W0,1.15*pas);
 vec2 dir=vec2(cos(ang),sin(ang)),nor=vec2(-dir.y,dir.x);
 float courbe=(s3-.5)*.16*L*(1.-position.x*position.x*4.);
 vec2 o=dir*position.x*L+nor*(position.y*W+courbe);
 vec3 k=c.rgb;
 float clairT=step(.9,h1(s*17.3))*smoothstep(.14,.22,d);         // touches claires
 vec3 comp=vec3(k.b,k.r*.6+k.b*.4,k.r);                 // couleur rompue
 k=mix(k,comp,.10*step(.72,h1(s*23.1)));
 float dec=step(kind,.5)*step(g.z,.5);k*=mix(mix(.68,.80,max(dec,step(.5,kind))),.97,h1(s*29.7));k=mix(vec3(dot(k,vec3(.33))),k,1.24);
 if(iV<-.05)k=mix(k,c.rgb*vec3(.93,.80,.74),.75);k=mix(k,vec3(.40,.35,.50),(iV<-.05?.05:.34)*(1.-smoothstep(.1,.6,lu)));k=mix(k,min(c.rgb*1.25+.2,1.),clairT);
 vCo=vec4(clamp(k,0.,1.),clamp(mix(.24+d*.50,.08+d*.66,dec),0.,.72)*force*mix(1.,.85,clairT)*smoothstep(0.,.12,vie-s2+.02)*vis*mix(1.,W0/W,.65));
 vU=vec2(position.x+.5,position.y);vG=s;vId=kind>.5?-1.:g.z;vDz=g.w;
 gl_Position=vec4(a+o*2./ecran,0.,1.);}`;
const TF = `precision highp float;in vec2 vU;in vec4 vCo;in float vG;flat in float vId;flat in float vDz;out vec4 o;uniform sampler2D grainT,geoT;uniform vec2 ecran;uniform float pas;
void main(){float e=smoothstep(1.,.25,abs(vU.y))*smoothstep(0.,.14,vU.x)*smoothstep(1.,.62,vU.x);
 float g=texture(grainT,vec2(vU.x*.12+fract(vG*17.31),vU.y*.018+fract(vG*31.17))).r;float a=vCo.a*e;
 if(vId>=0.){vec4 q=textureLod(geoT,gl_FragCoord.xy/ecran,0.);float lim=.55+vDz*.035;float cut=q.w<=0.?1.:max(step(.004,abs(q.z-vId)),smoothstep(lim,lim*2.2,abs(q.w-vDz)));a*=mix(1.,mix(.12,.35,step(.5,vId)),cut);}
 a*=mix(.45,1.,smoothstep(.05,.85,g+a*.35));
 if(a<.012)discard;o=vec4(vCo.rgb,a);}`;
const quad = new Float32Array([-.5, -1, 0, .5, -1, 0, .5, 1, 0, -.5, 1, 0]);
export function hasard(g) { return () => { g |= 0; g = g + 0x6D2B79F5 | 0; let t = Math.imul(g ^ g >>> 15, 1 | g); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
// geo : position, normal, color(a=vent .5+), trait (vec4 : longueur m, largeur m, densité/m², genre)
export function traits(geo, M, n, graine = 1, peau = false) {
  const P = geo.attributes.position.array, N = geo.attributes.normal.array, S = geo.attributes.trait.array, C = geo.attributes.color.array, I = geo.index.array;
  const nt = I.length / 3, cum = new Float32Array(nt); let tot = 0; const R = hasard(graine);
  for (let i = 0; i < nt; i++) {
    const a = I[i * 3] * 3, b = I[i * 3 + 1] * 3, c = I[i * 3 + 2] * 3;
    const ux = P[b] - P[a], uy = P[b + 1] - P[a + 1], uz = P[b + 2] - P[a + 2], vx = P[c] - P[a], vy = P[c + 1] - P[a + 1], vz = P[c + 2] - P[a + 2];
    tot += .5 * Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx) * S[I[i * 3] * 4 + 2]; cum[i] = tot;
  }
  n = Math.min(n, Math.ceil(tot)); if (!n) return null;
  const ip = new Float32Array(n * 3), inn = new Float32Array(n * 3), is = new Float32Array(n * 4), iv = new Float32Array(n);
  const si = peau && new Uint8Array(n * 4), sw = peau && new Uint8Array(n * 4), SI = peau && geo.attributes.skinIndex.array, SW = peau && geo.attributes.skinWeight.array;
  for (let k = 0; k < n; k++) {
    const x = R() * tot; let lo = 0, hi = nt - 1; while (lo < hi) { const m = lo + hi >> 1; if (cum[m] < x) lo = m + 1; else hi = m; }
    let r1 = R(), r2 = R(); if (r1 + r2 > 1) { r1 = 1 - r1; r2 = 1 - r2; } const r0 = 1 - r1 - r2, a = I[lo * 3], b = I[lo * 3 + 1], c = I[lo * 3 + 2];
    for (let j = 0; j < 3; j++) { ip[k * 3 + j] = P[a * 3 + j] * r0 + P[b * 3 + j] * r1 + P[c * 3 + j] * r2; inn[k * 3 + j] = N[a * 3 + j] * r0 + N[b * 3 + j] * r1 + N[c * 3 + j] * r2; }
    is[k * 4] = R(); is[k * 4 + 1] = S[a * 4]; is[k * 4 + 2] = S[a * 4 + 1]; is[k * 4 + 3] = S[a * 4 + 3]; iv[k] = C[a * 4 + 3] < .45 ? -.1 : Math.max(0, C[a * 4 + 3] - .5);
    if (peau) { const m = r0 > r1 && r0 > r2 ? a : r1 > r2 ? b : c; for (let j = 0; j < 4; j++) { si[k * 4 + j] = SI[m * 4 + j]; sw[k * 4 + j] = SW[m * 4 + j]; } }
  }
  const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.BufferAttribute(quad, 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
  const A = (nm, ar, s, no) => g.setAttribute(nm, new T.InstancedBufferAttribute(ar, s, no));
  A('iP', ip, 3); A('iN', inn, 3); A('iS', is, 4); A('iV', iv, 1); if (peau) { A('skinIndex', si, 4); A('skinWeight', sw, 4, true); }
  g.instanceCount = n;
  const m = new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: TV, fragmentShader: TF, defines: peau ? { PEAU: +peau === 1 ? 20 : +peau } : {}, transparent: true, depthTest: false, depthWrite: false, side: T.DoubleSide,
    uniforms: { ...commun, ...M.traitU, vie: { value: 1 }, force: { value: 1 }, ...(peau ? { os: null } : {}) } });
  const o = new T.Mesh(g, m); o.frustumCulled = false; o.layers.set(1); o.matrixAutoUpdate = false; return o;
}
// ---- Plein écran
const PV = `in vec3 position;out vec2 uv;void main(){uv=position.xy*.5+.5;gl_Position=vec4(position,1.);}`;
const FLOU = `precision highp float;in vec2 uv;out vec4 o;uniform sampler2D t;uniform vec2 d;void main(){vec4 s=vec4(0.);float w=0.;for(int i=-5;i<=5;i++){float k=exp(-float(i*i)*.09);vec4 c=texture(t,uv+d*float(i));s+=vec4(c.rgb*c.a,c.a)*k;w+=k;}o=vec4(s.a>0.?s.rgb/s.a:vec3(1.),s.a/w);}`;
const FOND = `precision highp float;in vec2 uv;out vec4 o;uniform sampler2D refT,geoT,flouT,grainT;uniform vec2 ecran;uniform float cran,pas,contour,voile,loin;uniform vec3 papier;uniform vec3 ciel;
${BRUIT}
vec4 geo(vec2 u){return textureLod(geoT,u,0.);}
float difference(vec4 a,vec4 b){
 if((a.w>0.)!=(b.w>0.))return 1.;
 if(a.w<=0.)return 0.;
 float z=max(.1,min(a.w,b.w));
 float k=smoothstep(.025,.13,abs(a.w-b.w)/z);
 float id=smoothstep(.01,.04,abs(a.z-b.z));
 if(a.z<-.5||b.z<-.5)id*=.25;
 return max(k,id);
}
vec3 couche(vec2 u,vec4 gg,vec4 fl,float bord,float g){
 vec4 net=textureLod(refT,u,0.);
 float fig=step(.5,gg.z);
 vec3 c=mix(fl.rgb,net.rgb,(gg.z<-.5?.25:fig>.5?.8:.74)*net.a);
 float cov=mix(fl.a,max(net.a,fl.a*.6),fig);
 float tooth=mix(.84,1.06,smoothstep(.2,.8,g));
 vec3 pa=papier*(1.-.018*(1.-g));
 pa=mix(pa,ciel,(1.-cov)*(1.-smoothstep(.0,.75,abs(u.y-.78)*1.5))*smoothstep(.35,.7,fb(u*vec2(2.2,5.)+3.))*.55*bord);
 return mix(pa,min(c*1.01+.02,1.),clamp(cov*bord*tooth*mix(.86,.82,fig),0.,1.));
}
void main(){
 vec2 px=1./ecran;vec2 a=uv*2.-1.;
 float g=texture(grainT,gl_FragCoord.xy/(256.*pas)).r;
 vec4 fl=texture(flouT,uv),gg=geo(uv);
 vec2 b=abs(a)*vec2(1.,.96);
 float bord=smoothstep(1.06,.62,max(b.x,b.y)+(fb(a*2.6+13.)-.5)*.55);
 vec3 r=couche(uv,gg,fl,bord,g);
 // silhouette estompée, sans trait de contour
 float distanceCam=gg.w>0.?gg.w:40.;
 float rayon=mix(4.8,2.2,smoothstep(30.,100.,distanceCam))*pas;
 vec2 dirs[8]=vec2[8](vec2(1.,0.),vec2(-1.,0.),vec2(0.,1.),vec2(0.,-1.),vec2(.707,.707),vec2(-.707,.707),vec2(.707,-.707),vec2(-.707,-.707));
 float bordDoux=0.;
 for(int i=0;i<8;i+=2){
   bordDoux+=difference(gg,geo(uv+dirs[i]*px*rayon*.55));
   bordDoux+=difference(gg,geo(uv+dirs[i+1]*px*rayon*.55));
 }
 bordDoux/=8.;
 if(bordDoux>.001){
   vec3 somme=r*2.;
   for(int i=0;i<8;i++){
     vec2 u=uv+dirs[i]*px*rayon*.65;
     vec4 q=geo(u),net=textureLod(refT,u,0.);
     float fig=step(.5,q.z);
     vec3 c=mix(fl.rgb,net.rgb,(q.z<-.5?.25:fig>.5?.8:.74)*net.a);
     float cov=mix(fl.a,max(net.a,fl.a*.6),fig);
     vec3 pa=papier*(1.-.018*(1.-g));
     pa=mix(pa,ciel,(1.-cov)*(1.-smoothstep(.0,.75,abs(u.y-.78)*1.5))*.28*bord);
     somme+=mix(pa,min(c*1.01+.02,1.),clamp(cov*bord*.95*mix(.86,.82,fig),0.,1.));
   }
   r=mix(r,somme/10.,smoothstep(0.,.38,bordDoux)*.88*bord);
 }
 r=mix(r,papier,voile);o=vec4(r,1.);
}
`;
export class Moteur {
  constructor(cv, o = {}) {
    this.r = new T.WebGLRenderer({ canvas: cv, antialias: false, alpha: false, powerPreference: 'high-performance' });
    this.r.autoClear = false; this.r.outputColorSpace = T.LinearSRGBColorSpace; this.qualite = o.qualite || 1;
    this.scene = new T.Scene(); this.scene.matrixWorldAutoUpdate = true; this.cam = new T.PerspectiveCamera(30, 1, .3, 900); this.cam.layers.enable(1);
    const n = 256, d = new Uint8Array(n * n * 4), R = hasard(5), f = new Float32Array(n * n); for (let i = 0; i < n * n; i++) f[i] = R();
    const at = (x, y) => f[((y + n) % n) * n + (x + n) % n];
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const v = at(x, y) * .34 + (at(x + 1, y) + at(x - 1, y) + at(x, y + 1) + at(x, y - 1)) * .165; const i = (y * n + x) * 4; d[i] = d[i + 1] = d[i + 2] = Math.max(0, Math.min(255, (v - .5) * 420 + 128)); d[i + 3] = 255; }
    this.grain = new T.DataTexture(d, n, n); this.grain.wrapS = this.grain.wrapT = T.RepeatWrapping; this.grain.magFilter = T.LinearFilter; this.grain.minFilter = T.LinearMipmapLinearFilter; this.grain.generateMipmaps = true; this.grain.anisotropy = Math.min(4, this.r.capabilities.getMaxAnisotropy()); this.grain.needsUpdate = true;
    this.ombre = new T.WebGLRenderTarget(1024, 1024, { depthTexture: new T.DepthTexture(1024, 1024, T.UnsignedIntType) }); commun.ombreT.value = this.ombre.depthTexture;
    this.lum = new T.OrthographicCamera(-26, 26, 26, -26, 1, 160);
    this.traitU = { refT: { value: null }, geoT: { value: null }, grainT: { value: this.grain }, ecran: { value: new T.Vector2() }, cran: { value: 0 }, echelle: { value: 1 }, pas: { value: 1 } };
    const fs = (f, u) => new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: PV, fragmentShader: f, uniforms: u, depthTest: false, depthWrite: false });
    this.mFlou = fs(FLOU, { t: { value: null }, d: { value: new T.Vector2() } });
    this.mFond = fs(FOND, { ...this.traitU, papier: commun.papier, loin: commun.loin, flouT: { value: null }, contour: { value: 1 }, voile: { value: 0 }, ciel: { value: new T.Color(.80, .87, .95) } });
    this.q = new T.Mesh(new T.PlaneGeometry(2, 2), this.mFlou); this.q.frustumCulled = false; this.qs = new T.Scene(); this.qs.add(this.q); this.qc = new T.Camera();
  }
  taille(w, h, dpr) {
    this.r.setPixelRatio(1); const W = Math.round(w * dpr), H = Math.round(h * dpr); this.r.setSize(W, H, false); this.cam.aspect = W / H; if (W > H * 1.2) this.cam.setViewOffset(W, H, -W * .075, 0, W, H); else this.cam.setViewOffset(W, H, 0, -H * .07, W, H); // la place de l'arbre
    const s = Math.min(1, 1500 / W), a = Math.round(W * s), b = Math.round(H * s);
    this.ref?.dispose(); this.f1?.dispose(); this.f2?.dispose();
    this.ref = new T.WebGLRenderTarget(a, b, { count: 2, type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: true });
    this.ref.textures[0].type = T.UnsignedByteType; this.ref.textures[1].minFilter = this.ref.textures[1].magFilter = T.NearestFilter;
    const o = { depthBuffer: false, minFilter: T.LinearFilter, magFilter: T.LinearFilter }; this.f1 = new T.WebGLRenderTarget(a >> 2, b >> 2, o); this.f2 = new T.WebGLRenderTarget(a >> 2, b >> 2, o);
    this.traitU.refT.value = this.ref.textures[0]; this.traitU.geoT.value = this.ref.textures[1]; this.traitU.ecran.value.set(W, H); this.traitU.pas.value = Math.max(.8, H / 760);
    this.mFond.uniforms.flouT.value = this.f2.texture;
  }
  passe(m, c) { this.q.material = m; this.r.setRenderTarget(c); this.r.render(this.qs, this.qc); }
  dessine(t, foyer, demi = 26) {
    const r = this.r, S = this.scene, c = this.cam; commun.temps.value = t; this.traitU.cran.value = (t * 1.6) % 3000;
    this.traitU.echelle.value = this.traitU.ecran.value.y / (2 * Math.tan(c.fov * Math.PI / 360));
    commun.foyer.value.copy(foyer); const l = this.lum; if (l.right !== demi) { l.left = l.bottom = -demi; l.right = l.top = demi; l.far = 160 + (demi - 26) * 2.6; } l.position.copy(foyer).addScaledVector(commun.soleil.value, 80 + (demi - 26) * 1.3); l.lookAt(foyer); l.updateMatrixWorld(); l.updateProjectionMatrix();
    commun.ombreM.value.multiplyMatrices(l.projectionMatrix, l.matrixWorldInverse);
    const ms = []; S.traverseVisible(o => { if (o.isMesh && o.layers.mask === 1) ms.push(o); });
    c.layers.set(0); const ec = commun.ombreT.value; commun.ombreT.value = this.grain;
    for (const o of ms) { o.userData.m = o.material; o.material = o.material.ombre; } r.setRenderTarget(this.ombre); r.setClearColor(0xffffff, 1); r.clear(); r.render(S, l);
    for (const o of ms) o.material = o.userData.m; commun.ombreT.value = ec;
    r.setRenderTarget(this.ref); r.setClearColor(0x000000, 0); r.clear(); r.render(S, c);
    this.mFlou.uniforms.t.value = this.ref.textures[0]; this.mFlou.uniforms.d.value.set(1.5 / this.f1.width, 0); this.passe(this.mFlou, this.f1);
    this.mFlou.uniforms.t.value = this.f1.texture; this.mFlou.uniforms.d.value.set(0, 1.5 / this.f1.height); this.passe(this.mFlou, this.f2);
    this.passe(this.mFond, null); c.layers.set(1); r.setRenderTarget(null); r.render(S, c); c.layers.enable(0);
  }
}
