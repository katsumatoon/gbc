#!/usr/bin/env python3
# Real-look v2 rollout to remaining 16 simulators (Oldham already done).
# Exact string replacements with assertions; any mismatch aborts before writing that file.
import pathlib, re, sys
FILES = ['GBC_4module_ball_loop.html', 'GBC_4module_ball_loop_v22.html', 'GBC_Akiyuky_Belt-Module.html', 'GBC_Akiyuky_Cup-to-Cup.html', 'GBC_Akiyuky_Cup-to-Cup_cupAngle.html', 'GBC_Hiro_AlongTheRing.html', 'GBC_Katsumata_Oldham_VR.html', 'GBC_Katsumata_Pick-and-Release.html', 'GBC_Katsumata_Shooter.html', 'GBC_Rin_Ellipse.html', 'GBC_Rin_Ellipse_VR.html', 'GBC_Rin_GenevaStop.html', 'GBC_Rin_GenevaStop_v15.html', 'GBC_Rin_GenevaStop_v17.html', 'Rin_Ellipse_GBC_v11_AR.html', 'oldham-sim-palette-v2-small.html']
GENEVA = {'GBC_Rin_GenevaStop.html','GBC_Rin_GenevaStop_v15.html','GBC_Rin_GenevaStop_v17.html'}
R = [('pc.z-=shp.y;float k=.75*sinv;', 'pc.z-=shp.y;float k=.75*sinv*(real2>.5?2.6:1.);'), ('if(real2<.5)return s4;float k2=k*2.2;', 'if(real2<.5)return s4;float k2=k*1.9;'), ('layout(location=0) out vec4 o0;', 'float vhash(vec3 p){p=fract(p*.3183099+vec3(.1,.17,.13));p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}float vnoise(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(vhash(i),vhash(i+vec3(1,0,0)),f.x),mix(vhash(i+vec3(0,1,0)),vhash(i+vec3(1,1,0)),f.x),f.y),mix(mix(vhash(i+vec3(0,0,1)),vhash(i+vec3(1,0,1)),f.x),mix(vhash(i+vec3(0,1,1)),vhash(i+vec3(1,1,1)),f.x),f.y),f.z);}layout(location=0) out vec4 o0;'), ('vec3 hp=floor(w*1.7);float hn=fract(sin(dot(hp,vec3(12.9898,78.233,37.719)))*43758.5453);\n    float hn2=fract(sin(dot(hp+7.,vec3(26.651,41.317,9.173)))*28001.8384);\n    vec3 nn=normalize(n+(vec3(hn,hn2,fract(hn*7.31+hn2*3.17))-.5)*.055);', 'float hn=vnoise(w*1.35);float hn2=vnoise(w*1.35+19.7);\n    vec3 nn=normalize(n+(vec3(hn,hn2,vnoise(w*1.35+47.3))-.5)*.020);'), ('vec3 amb=mix(vec3(.34,.32,.29),vec3(.55,.59,.65),hemi)*ltp.y*mix(vec3(1.),ltc,.45);\n    float shs=mix(1.,sh,clamp(ltp.w,0.,1.4));vec3 lit=b*(amb+(.88*ndn*shs+.20*wrap*wrap)*ltp.x*ltc);', 'vec3 amb=mix(vec3(.17,.20,.27),vec3(.44,.52,.64),hemi)*ltp.y*mix(vec3(1.),ltc,.45);\n    float dif=pow(clamp((dot(nn,Lm)+.48)/1.48,0.,1.),1.35);\n    float shs=mix(1.,sh,clamp(ltp.w,0.,1.4));vec3 lit=b*(amb+(1.14*dif*shs+.24*wrap*wrap)*ltp.x*ltc);'), ('float ndh=max(dot(nn,H),0.),rg=.24+.13*hn,', 'float ndh=max(dot(nn,H),0.),rg=.36+.07*hn,'), ('float spc=D*fres*ndn*shs*1.15*ltp.x;', 'float spc=D*fres*max(dif,ndn)*shs*1.7*ltp.x;'), ('vec3 env=mix(vec3(.30,.27,.24),vec3(.62,.68,.78),smoothstep(-.35,.75,rv.y));\n    env+=vec3(1.15,1.05,.88)*pow(max(dot(rv,Lm),0.),26.)*1.5;\n    env+=vec3(.55,.60,.70)*pow(max(dot(rv,normalize(vec3(.55,.25,-.45))),0.),8.)*.35;\n    env*=mix(vec3(1.),ltc,.7)*(.35+.65*ltp.y);vec3 envR=env*fres*(1.-rg*.55)*(.35+.65*shs);', 'vec3 env=mix(vec3(.015,.025,.05),vec3(.30,.38,.50),smoothstep(-.45,.85,rv.y));\n    float sb=max(dot(rv,Lm),0.);\n    env+=vec3(1.25,1.18,1.05)*(pow(sb,6.)*.50+pow(sb,42.)*1.1);\n    env+=vec3(.45,.58,.85)*pow(max(dot(rv,normalize(vec3(.62,.30,-.55))),0.),9.)*.55;\n    env*=mix(vec3(1.),ltc,.7)*(.30+.70*ltp.y);vec3 envR=env*fres*(1.-rg*.40)*(.45+.55*shs)*1.25;'), ('vec3 rim=vec3(.75,.82,.92)*pow(1.-ndv,3.5)*.14*(.4+.6*shs);', 'float bev=smoothstep(.30,.90,length(abs(dFdx(n))+abs(dFdy(n))));vec3 rim=vec3(.80,.88,1.)*pow(1.-ndv,3.)*.20*(.35+.65*shs)*(.45+.55*dif)+vec3(1.,.97,.90)*bev*.16*(.25+.75*max(dot(n,Lm),0.))*(.35+.65*shs);'), ('uniform float orth,zoff,arm,rl,aor,gain,edg,blk,rl2;', 'uniform float orth,zoff,arm,rl,aor,gain,edg,blk,rl2,stu;'), ('base*=1.-(rl2>.5?.72:.55)*ao/8.;', 'base*=1.-(rl2>.5?.58*pow(ao/8.,1.35):.55*ao/8.);'), ('vec3 base=has?c.rgb:(c.a>0.?c.rgb+bg*(1.-c.a):bg);float al=has?1.:c.a;', 'vec3 bk=stu>.5?mix(vec3(.012,.06,.16),vec3(0.),smoothstep(.16,.74,p.y))+vec3(.03,.06,.11)*pow(max(0.,1.-length((p-vec2(.5,.42))*vec2(1.15,1.55))),2.):bg;\n vec3 base=has?c.rgb:(c.a>0.?c.rgb+bk*(1.-c.a):bk);float al=stu>.5?1.:(has?1.:c.a);'), ('if(rl2>.5){e*=.38;if(has){float l=dot(base,vec3(.2126,.7152,.0722));base=mix(vec3(l),base,1.10);\n   vec3 x=max(base,vec3(0.))*1.22;vec3 ac=clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.);\n   base=mix(ac,clamp(pow(max(base,vec3(0.)),vec3(.94))*1.02,0.,1.),.38);}\n  float vig=arm>.5?1.:1.-.20*smoothstep(.45,1.05,length(p-.5)*1.35);base*=vig;if(!has)base*=ltc*(.30+.70*ltp.x)*(.5+.5*ltp.y);}', 'if(rl2>.5){e*=.05;if(has){float l=dot(base,vec3(.2126,.7152,.0722));base=mix(vec3(l),base,1.22);\n   vec3 x=max(base,vec3(0.))*1.62;vec3 ac=clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.);\n   base=mix(ac,clamp(pow(max(base,vec3(0.)),vec3(.94))*1.02,0.,1.),.22);}\n  float vig=stu>.5?1.-.34*smoothstep(.32,1.12,length(p-.5)*1.35):(arm>.5?1.:1.-.20*smoothstep(.45,1.05,length(p-.5)*1.35));base*=vig;if(!has&&stu<.5)base*=ltc*(.30+.70*ltp.x)*(.5+.5*ltp.y);}'), ("gl.uniform1f(uc('rl2'),(vo&&vo.real2)?1:0);", "gl.uniform1f(uc('rl2'),(vo&&vo.real2)?1:0);gl.uniform1f(uc('stu'),(vo&&vo.stu)?1:0);"), ("const rvo=window.__REAL?{vx:pn.x,vy:pn.y,ar:true,cssW:cv.clientWidth,sh:window.__realShadow(opq,blAll),pre:(q)=>arGroundPre(q,window.__realSh),aor:9,bri:1,vm:'lego',real2:1}", "const rvo=window.__REAL?{vx:pn.x,vy:pn.y,ar:true,cssW:cv.clientWidth,sh:window.__realShadow(opq,blAll),pre:(q)=>arGroundPre(q,window.__realSh),aor:8,bri:1,vm:'lego',real2:1,stu:$('bgp').value==='#20242b'?1:0}"), ('const S=(vo&&vo.ar)?1:((SSAA_ON&&window.__dynSS!==false&&w*h<1.6e6)?2:1),iw=w*S,ih=h*S;ensure(iw,ih);', 'const S=(vo&&vo.ssaa)?((w*2<=8192&&h*2<=8192)?2:1):((vo&&vo.ar)?1:((SSAA_ON&&window.__dynSS!==false&&w*h<1.6e6)?2:1)),iw=w*S,ih=h*S;if(vo&&vo.ssaa){window.__SSAA_S=S;window.__SSAA_W=w;window.__SSAA_H=h;window.__SSAA_IW=iw;window.__SSAA_IH=ih}ensure(iw,ih);'), ("(window.__dynSS===false&&SSAA_ON?' / SSAA切':'')", "(window.__dynSS===false&&SSAA_ON&&!window.__REAL?' / SSAA切':'')"), ("real2:1,stu:$('bgp').value==='#20242b'?1:0}", "real2:1,ssaa:1,stu:$('bgp').value==='#20242b'?1:0}"), ("gl.uniform4f(AR.gU.sp,1/sh.size,sh.bias,IS_MOBILE?5:9,.55*(((window.__REAL||AR.vm==='real')&&window.__LT)?Math.min(1.4,Math.max(0,window.__LT.shadow)):1));", "const _rl=(window.__REAL||AR.vm==='real');gl.uniform4f(AR.gU.sp,1/sh.size,sh.bias,_rl?(IS_MOBILE?9:17):(IS_MOBILE?5:9),(_rl?.78:.55)*((_rl&&window.__LT)?Math.min(1.4,Math.max(0,window.__LT.shadow)):1));"), ("standard:{label:'標準',az:-52,el:60,key:1,amb:1,temp:0,shadow:1}", "standard:{label:'標準',az:-38,el:52,key:1.32,amb:.72,temp:-.08,shadow:1.05}"), ("studio:{label:'スタジオ',az:-35,el:65,key:1.1,amb:1.35,temp:-.05,shadow:.45}", "studio:{label:'スタジオ',az:-30,el:47,key:1.38,amb:.42,temp:-.10,shadow:.95}")]
GENEVA_R = [('vec3 env=mix(vec3(.30,.27,.24),vec3(.62,.68,.78),smoothstep(-.35,.75,-rv.y));\n    env+=vec3(1.15,1.05,.88)*pow(max(dot(rv,Lm),0.),26.)*1.5;\n    env+=vec3(.55,.60,.70)*pow(max(dot(rv,normalize(vec3(.55,-.25,-.45))),0.),8.)*.35;\n    env*=mix(vec3(1.),ltc,.7)*(.35+.65*ltp.y);vec3 envR=env*fres*(1.-rg*.55)*(.35+.65*shs);', 'vec3 env=mix(vec3(.015,.025,.05),vec3(.30,.38,.50),smoothstep(-.45,.85,-rv.y));\n    float sb=max(dot(rv,Lm),0.);\n    env+=vec3(1.25,1.18,1.05)*(pow(sb,6.)*.50+pow(sb,42.)*1.1);\n    env+=vec3(.45,.58,.85)*pow(max(dot(rv,normalize(vec3(.62,-.30,-.55))),0.),9.)*.55;\n    env*=mix(vec3(1.),ltc,.7)*(.30+.70*ltp.y);vec3 envR=env*fres*(1.-rg*.40)*(.45+.55*shs)*1.25;'), ('uniform float arm,gain,edg,blk,rl,aor,rl2;', 'uniform float arm,gain,edg,blk,rl,aor,rl2,stu;'), ("gl.uniform1f(u(PC,'rl2'),o.real2?1:0);", "gl.uniform1f(u(PC,'rl2'),o.real2?1:0);gl.uniform1f(u(PC,'stu'),o.stu?1:0);"), ("const rvo=(mode==='real')?{vx:pn.x,vy:pn.y,ar:true,sh:realSh,pre:realSh?(m)=>arGroundPre(m,realSh):null,aor:9,bri:1,vm:'lego',real2:1}", "const rvo=(mode==='real')?{vx:pn.x,vy:pn.y,ar:true,sh:realSh,pre:realSh?(m)=>arGroundPre(m,realSh):null,aor:8,bri:1,vm:'lego',real2:1,ssaa:1,stu:$('bgp').value==='#20242b'?1:0}"), ('const S=ar?1:((QP[qCur].ss&&window.__dynSS!==false&&w*h<2.4e6)?2:1),iw=w*S,ih=h*S;gEnsure(iw,ih);', 'const S=o.ssaa?((w*2<=8192&&h*2<=8192)?2:1):(ar?1:((QP[qCur].ss&&window.__dynSS!==false&&w*h<2.4e6)?2:1)),iw=w*S,ih=h*S;if(o.ssaa){window.__SSAA_S=S;window.__SSAA_W=w;window.__SSAA_H=h;window.__SSAA_IW=iw;window.__SSAA_IH=ih}gEnsure(iw,ih);'), ("(window.__dynSS===false&&QP[qCur].ss?' SSAA切':'')", "(window.__dynSS===false&&QP[qCur].ss&&!window.__REAL?' SSAA切':'')"), ("(window.__dynSS===false&&QP[qCur].ss?' / SSAA切':'')", "(window.__dynSS===false&&QP[qCur].ss&&!window.__REAL?' / SSAA切':'')")]

# indices in R replaced by GENEVA_R for geneva files: env=7, composite uniform=9,
# stu pass=13, rvo=14, ssaa=15, fps=16, ssaa-add=17 (folded into geneva rvo)
SKIP_GENEVA = {7,9,13,14,15,16,17}
root = pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else pathlib.Path(".")
outdir = pathlib.Path(sys.argv[2]) if len(sys.argv)>2 else None
for name in FILES:
    p = root/name
    s = p.read_text(encoding="utf-8")
    orig = s
    reps = [(o,n) for i,(o,n) in enumerate(R) if not (name in GENEVA and i in SKIP_GENEVA)]
    if name in GENEVA:
        reps += GENEVA_R
    for old,new in reps:
        n = s.count(old)
        if n == 0:
            print("NOT FOUND", name, old[:100]); sys.exit(1)
        if n > 1:
            print("MULTIPLE", n, name, old[:100]); sys.exit(1)
        s = s.replace(old,new)
    # lighting saved-settings key bump light1 -> light2 (per-file key names differ)
    s2, cnt = re.subn(r"(gbc_(?:real_[A-Za-z0-9_]+_|)light)1\b", r"\g<1>2", s)
    # above pattern may not match gbc_light1; handle both explicitly:
    if cnt == 0:
        s2, cnt = re.subn(r"gbc_light1", "gbc_light2", s)
    if cnt == 0:
        print("NO LIGHT KEY", name); sys.exit(1)
    s = s2
    dest = (outdir/name) if outdir else p
    if outdir: outdir.mkdir(parents=True, exist_ok=True)
    dest.write_text(s, encoding="utf-8")
    print("ok", name, "lightkey x%d"%cnt, "delta", len(s)-len(orig))
# README: note v2 is now on all simulators
rp = root/"README.md"
if rp.exists():
    r = rp.read_text(encoding="utf-8")
    old = "全シミュレータがリアルモード対応（表示セレクトで「リアル」を選択。影・質感・発色で本物のレゴらしく表示）。"
    new = "全シミュレータがリアルモード対応（表示セレクトで「リアル」を選択。柔らかい主光・質感・面取り風ハイライトの見た目v2で本物のレゴらしく表示し、通常表示リアルではSSAA常時ON。背景で「ダーク」を選ぶと黒〜濃紺のスタジオ背景、既定の水色（説明書風）は従来どおり）。"
    if old in r:
        r = r.replace(old,new)
        # Oldham line no longer special
        r = r.replace("。リアルモード見た目v2（柔らかい主光・質感・面取り風ハイライト、通常表示リアルではSSAA常時ON。背景で「ダーク」を選ぶと黒〜濃紺のスタジオ背景、既定の水色（説明書風）は従来どおり）", "")
        dest = (outdir/"README.md") if outdir else rp
        dest.write_text(r, encoding="utf-8")
        print("ok README.md")
    else:
        print("README anchor not found (skipped)")
print("ALL OK")

