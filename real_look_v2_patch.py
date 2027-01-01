#!/usr/bin/env python3
# Real-look v2: reference (Tech Build Lab) studio rendering approximation.
# Small exact string replacements only, so the same patch can be applied
# to the other simulators (assertions fail loudly if a file differs).
import pathlib, sys
src = pathlib.Path("GBC_Katsumata_Oldham.html")
dst = pathlib.Path("GBC_Katsumata_Oldham.html")
s = src.read_text(encoding='utf-8')
R = []
def rep(old, new):
    R.append((old, new))

# --- 1. Shadow PCF: much wider penumbra in real mode (big softbox) ---
rep("pc.z-=shp.y;float k=.75*sinv;",
    "pc.z-=shp.y;float k=.75*sinv*(real2>.5?2.6:1.);")
rep("if(real2<.5)return s4;float k2=k*2.2;",
    "if(real2<.5)return s4;float k2=k*1.9;")

# --- 2. Geometry shader, real2 branch ---
# smooth value noise (trilinear) instead of per-cell hash: ABS is glossy,
# the old cell noise read as sandpaper. Very faint normal/roughness mottle only.
rep("layout(location=0) out vec4 o0;",
    "float vhash(vec3 p){p=fract(p*.3183099+vec3(.1,.17,.13));p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}"
    "float vnoise(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);"
    "return mix(mix(mix(vhash(i),vhash(i+vec3(1,0,0)),f.x),mix(vhash(i+vec3(0,1,0)),vhash(i+vec3(1,1,0)),f.x),f.y),"
    "mix(mix(vhash(i+vec3(0,0,1)),vhash(i+vec3(1,0,1)),f.x),mix(vhash(i+vec3(0,1,1)),vhash(i+vec3(1,1,1)),f.x),f.y),f.z);}"
    "layout(location=0) out vec4 o0;")
rep("""vec3 hp=floor(w*1.7);float hn=fract(sin(dot(hp,vec3(12.9898,78.233,37.719)))*43758.5453);
    float hn2=fract(sin(dot(hp+7.,vec3(26.651,41.317,9.173)))*28001.8384);
    vec3 nn=normalize(n+(vec3(hn,hn2,fract(hn*7.31+hn2*3.17))-.5)*.055);""",
    """float hn=vnoise(w*1.35);float hn2=vnoise(w*1.35+19.7);
    vec3 nn=normalize(n+(vec3(hn,hn2,vnoise(w*1.35+47.3))-.5)*.020);""")
# dark cool ambient + wrap diffuse for the key itself (soft terminator / SSS feel)
rep("""vec3 amb=mix(vec3(.34,.32,.29),vec3(.55,.59,.65),hemi)*ltp.y*mix(vec3(1.),ltc,.45);
    float shs=mix(1.,sh,clamp(ltp.w,0.,1.4));vec3 lit=b*(amb+(.88*ndn*shs+.20*wrap*wrap)*ltp.x*ltc);""",
    """vec3 amb=mix(vec3(.17,.20,.27),vec3(.44,.52,.64),hemi)*ltp.y*mix(vec3(1.),ltc,.45);
    float dif=pow(clamp((dot(nn,Lm)+.48)/1.48,0.,1.),1.35);
    float shs=mix(1.,sh,clamp(ltp.w,0.,1.4));vec3 lit=b*(amb+(1.14*dif*shs+.24*wrap*wrap)*ltp.x*ltc);""")
# broader GGX (softbox highlight), stronger
rep("float ndh=max(dot(nn,H),0.),rg=.24+.13*hn,",
    "float ndh=max(dot(nn,H),0.),rg=.36+.07*hn,")
rep("float spc=D*fres*ndn*shs*1.15*ltp.x;",
    "float spc=D*fres*max(dif,ndn)*shs*1.7*ltp.x;")
# dark studio environment: near-black room + one big softbox + cool rim strip
rep("""vec3 env=mix(vec3(.30,.27,.24),vec3(.62,.68,.78),smoothstep(-.35,.75,rv.y));
    env+=vec3(1.15,1.05,.88)*pow(max(dot(rv,Lm),0.),26.)*1.5;
    env+=vec3(.55,.60,.70)*pow(max(dot(rv,normalize(vec3(.55,.25,-.45))),0.),8.)*.35;
    env*=mix(vec3(1.),ltc,.7)*(.35+.65*ltp.y);vec3 envR=env*fres*(1.-rg*.55)*(.35+.65*shs);""",
    """vec3 env=mix(vec3(.015,.025,.05),vec3(.30,.38,.50),smoothstep(-.45,.85,rv.y));
    float sb=max(dot(rv,Lm),0.);
    env+=vec3(1.25,1.18,1.05)*(pow(sb,6.)*.50+pow(sb,42.)*1.1);
    env+=vec3(.45,.58,.85)*pow(max(dot(rv,normalize(vec3(.62,.30,-.55))),0.),9.)*.55;
    env*=mix(vec3(1.),ltc,.7)*(.30+.70*ltp.y);vec3 envR=env*fres*(1.-rg*.40)*(.45+.55*shs)*1.25;""")
# stronger cool rim (bevel highlight substitute)
# pseudo-bevel: flat face normals jump across an edge, so screen-space
# derivatives of n spike only on sharp edges (curved facets stay below the
# threshold). Add a thin warm highlight there, gated by key light + shadow.
rep("vec3 rim=vec3(.75,.82,.92)*pow(1.-ndv,3.5)*.14*(.4+.6*shs);",
    "float bev=smoothstep(.30,.90,length(abs(dFdx(n))+abs(dFdy(n))));"
    "vec3 rim=vec3(.80,.88,1.)*pow(1.-ndv,3.)*.20*(.35+.65*shs)*(.45+.55*dif)"
    "+vec3(1.,.97,.90)*bev*.16*(.25+.75*max(dot(n,Lm),0.))*(.35+.65*shs);")

# --- 3. Composite shader: studio backdrop, AO, edges, tonemap, vignette ---
rep("uniform float orth,zoff,arm,rl,aor,gain,edg,blk,rl2;",
    "uniform float orth,zoff,arm,rl,aor,gain,edg,blk,rl2,stu;")
# AO was a grain source too (8 binary-ish taps, strengthened last time):
# soften strength and curve so it reads as occlusion, not speckle.
rep("base*=1.-(rl2>.5?.72:.55)*ao/8.;",
    "base*=1.-(rl2>.5?.58*pow(ao/8.,1.35):.55*ao/8.);")
rep("""vec3 base=has?c.rgb:(c.a>0.?c.rgb+bg*(1.-c.a):bg);float al=has?1.:c.a;""",
    """vec3 bk=stu>.5?mix(vec3(.012,.06,.16),vec3(0.),smoothstep(.16,.74,p.y))+vec3(.03,.06,.11)*pow(max(0.,1.-length((p-vec2(.5,.42))*vec2(1.15,1.55))),2.):bg;
 vec3 base=has?c.rgb:(c.a>0.?c.rgb+bk*(1.-c.a):bk);float al=stu>.5?1.:(has?1.:c.a);""")
rep("""if(rl2>.5){e*=.38;if(has){float l=dot(base,vec3(.2126,.7152,.0722));base=mix(vec3(l),base,1.10);
   vec3 x=max(base,vec3(0.))*1.22;vec3 ac=clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.);
   base=mix(ac,clamp(pow(max(base,vec3(0.)),vec3(.94))*1.02,0.,1.),.38);}
  float vig=arm>.5?1.:1.-.20*smoothstep(.45,1.05,length(p-.5)*1.35);base*=vig;if(!has)base*=ltc*(.30+.70*ltp.x)*(.5+.5*ltp.y);}""",
    """if(rl2>.5){e*=.05;if(has){float l=dot(base,vec3(.2126,.7152,.0722));base=mix(vec3(l),base,1.22);
   vec3 x=max(base,vec3(0.))*1.62;vec3 ac=clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.);
   base=mix(ac,clamp(pow(max(base,vec3(0.)),vec3(.94))*1.02,0.,1.),.22);}
  float vig=stu>.5?1.-.34*smoothstep(.32,1.12,length(p-.5)*1.35):(arm>.5?1.:1.-.20*smoothstep(.45,1.05,length(p-.5)*1.35));base*=vig;if(!has&&stu<.5)base*=ltc*(.30+.70*ltp.x)*(.5+.5*ltp.y);}""")
# pass stu uniform in render()
rep("gl.uniform1f(uc('rl2'),(vo&&vo.real2)?1:0);",
    "gl.uniform1f(uc('rl2'),(vo&&vo.real2)?1:0);gl.uniform1f(uc('stu'),(vo&&vo.stu)?1:0);")
# Studio backdrop only when the user picked the dark background.
# NOTE: the default bg option IS #d4ecf7 "水色（説明書風）", so keying the
# gradient off the default made 説明書風 render black (user bug report).
# Key it off ダーク (#20242b) instead so the select label matches the bg:
# 説明書風/白/任意色 stay their own color even in real mode.
rep("const rvo=window.__REAL?{vx:pn.x,vy:pn.y,ar:true,cssW:cv.clientWidth,sh:window.__realShadow(opq,blAll),pre:(q)=>arGroundPre(q,window.__realSh),aor:9,bri:1,vm:'lego',real2:1}",
    "const rvo=window.__REAL?{vx:pn.x,vy:pn.y,ar:true,cssW:cv.clientWidth,sh:window.__realShadow(opq,blAll),pre:(q)=>arGroundPre(q,window.__realSh),aor:8,bri:1,vm:'lego',real2:1,stu:$('bgp').value==='#20242b'?1:0}")

# Variant D (user choice): SSAA always on in normal-view real mode.
# vo.ssaa is set only by the normal-view real pane, so AR/VR (ar without
# ssaa) and real-OFF keep the original conditions untouched. Quality level,
# the old 1.6Mpx cap and the adaptive __dynSS switch no longer turn SSAA
# off here. Only safety cap left: internal size must fit an 8192px texture
# dimension (8K-class canvases), otherwise the FBO would be incomplete.
# Adaptive dynScale / quality px caps still bound the base canvas size.
rep("const S=(vo&&vo.ar)?1:((SSAA_ON&&window.__dynSS!==false&&w*h<1.6e6)?2:1),iw=w*S,ih=h*S;ensure(iw,ih);",
    "const S=(vo&&vo.ssaa)?((w*2<=8192&&h*2<=8192)?2:1):((vo&&vo.ar)?1:((SSAA_ON&&window.__dynSS!==false&&w*h<1.6e6)?2:1)),iw=w*S,ih=h*S;"
    "if(vo&&vo.ssaa){window.__SSAA_S=S;window.__SSAA_W=w;window.__SSAA_H=h;window.__SSAA_IW=iw;window.__SSAA_IH=ih}ensure(iw,ih);")
# fps label must not claim SSAA is off while real mode keeps it on
rep("(window.__dynSS===false&&SSAA_ON?' / SSAA切':'')",
    "(window.__dynSS===false&&SSAA_ON&&!window.__REAL?' / SSAA切':'')")
rep("real2:1,stu:$('bgp').value==='#20242b'?1:0}",
    "real2:1,ssaa:1,stu:$('bgp').value==='#20242b'?1:0}")

# --- 4. Ground shadow: softer + a bit denser in real mode ---
rep("gl.uniform4f(AR.gU.sp,1/sh.size,sh.bias,IS_MOBILE?5:9,.55*(((window.__REAL||AR.vm==='real')&&window.__LT)?Math.min(1.4,Math.max(0,window.__LT.shadow)):1));",
    "const _rl=(window.__REAL||AR.vm==='real');gl.uniform4f(AR.gU.sp,1/sh.size,sh.bias,_rl?(IS_MOBILE?9:17):(IS_MOBILE?5:9),(_rl?.78:.55)*((_rl&&window.__LT)?Math.min(1.4,Math.max(0,window.__LT.shadow)):1));")

# --- 5. Lighting defaults: standard = reference-like studio; studio preset closer ---
rep("standard:{label:'標準',az:-52,el:60,key:1,amb:1,temp:0,shadow:1}",
    "standard:{label:'標準',az:-38,el:52,key:1.32,amb:.72,temp:-.08,shadow:1.05}")
rep("studio:{label:'スタジオ',az:-35,el:65,key:1.1,amb:1.35,temp:-.05,shadow:.45}",
    "studio:{label:'スタジオ',az:-30,el:47,key:1.38,amb:.42,temp:-.10,shadow:.95}")
# bump saved-settings key so the new default actually reaches existing users
rep("gbc_real_old1_light1", "gbc_real_old1_light2")

for old, new in R:
    n = s.count(old)
    if n == 0:
        print("NOT FOUND:", old[:120]); sys.exit(1)
    # light key appears twice (load+save); everything else must be unique
    if n > 1 and 'light1' not in old:
        print("MULTIPLE", n, old[:120]); sys.exit(1)
    s = s.replace(old, new)
    print("ok x%d  %s" % (n, old[:70].replace("\n", " ")))
dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_text(s, encoding='utf-8')
print("wrote", dst, len(s))

# README: note real-look v2 on the Oldham line only
rp = pathlib.Path("README.md")
r = rp.read_text(encoding='utf-8')
old = "- [GBC_Katsumata_Oldham.html](https://katsumatoon.github.io/gbc/GBC_Katsumata_Oldham.html) — KatsumataのOldham Coupling\n"
new = "- [GBC_Katsumata_Oldham.html](https://katsumatoon.github.io/gbc/GBC_Katsumata_Oldham.html) — KatsumataのOldham Coupling。リアルモード見た目v2（柔らかい主光・質感・面取り風ハイライト、通常表示リアルではSSAA常時ON。背景で「ダーク」を選ぶと黒〜濃紺のスタジオ背景、既定の水色（説明書風）は従来どおり）\n"
assert r.count(old) == 1, "README anchor"
rp.write_text(r.replace(old, new), encoding='utf-8')
print("README updated")
