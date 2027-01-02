#!/usr/bin/env python3
# AR軽量リアル: AR+リアルON時のみ軽いシェーディング経路を使う (VR軽量リアルと同じ削り方)。
# vrl フラグが 0 の通常表示・VR・ARリアルOFF は従来と同一動作。
# ?arl=0 で従来のフルリアルに戻せる (A/B比較用)。
# 使い方: ar_light_patch.py <repo_dir>  (対象18件+READMEをその場で書き換える)
import sys, pathlib
root = pathlib.Path(sys.argv[1])

NORMAL = """GBC_4module_ball_loop.html GBC_4module_ball_loop_v22.html
GBC_Akiyuky_Belt-Module.html GBC_Akiyuky_Cup-to-Cup.html
GBC_Akiyuky_Cup-to-Cup_cupAngle.html GBC_Hiro_AlongTheRing.html
GBC_Katsumata_Oldham.html GBC_Katsumata_Oldham_VR.html
GBC_Katsumata_Pick-and-Release.html GBC_Katsumata_Shooter.html
GBC_Rin_Ellipse.html GBC_Rin_Ellipse_VR.html
Rin_Ellipse_GBC_v11_AR.html oldham-sim-palette-v2-small.html""".split()
VRLIGHT = ["GBC_Katsumata_Oldham_VRlight.html"]
GENEVA = """GBC_Rin_GenevaStop.html GBC_Rin_GenevaStop_v15.html
GBC_Rin_GenevaStop_v17.html""".split()

# シェーダ側の軽量経路 (VR軽量リアル patch.py と同一。vrl=0 では従来と同一式)
SHADER = [
 ("uniform float sinv,real,wht,real2;",
  "uniform float sinv,real,wht,real2,vrl;", 1),
 ("if(real2<.5)return s4;float k2=k*1.9;",
  "if(real2<.5||vrl>.5)return s4;float k2=k*1.9;", 1),
 ("float hn=vnoise(w*1.35);float hn2=vnoise(w*1.35+19.7);\n    vec3 nn=normalize(n+(vec3(hn,hn2,vnoise(w*1.35+47.3))-.5)*.020);",
  "float hn=vrl>.5?.5:vnoise(w*1.35);\n    vec3 nn=vrl>.5?n:normalize(n+(vec3(hn,vnoise(w*1.35+19.7),vnoise(w*1.35+47.3))-.5)*.020);", 1),
 ("float D=a2/(3.14159*den*den);",
  "float D=vrl>.5?0.:a2/(3.14159*den*den);", 1),
 ("float spc=D*fres*max(dif,ndn)*shs*1.7*ltp.x;",
  "float spc=(vrl>.5?pow(ndh,60.)*2.2:D*1.7)*fres*max(dif,ndn)*shs*ltp.x;", 1),
 ("env+=vec3(1.25,1.18,1.05)*(pow(sb,6.)*.50+pow(sb,42.)*1.1);",
  "env+=vec3(1.25,1.18,1.05)*(pow(sb,6.)*.50+(vrl>.5?0.:pow(sb,42.)*1.1));", 1),
 ("env+=vec3(.45,.58,.85)*pow(max(dot(rv,normalize(vec3(.62,.30,-.55))),0.),9.)*.55;",
  "env+=vrl>.5?vec3(0.):vec3(.45,.58,.85)*pow(max(dot(rv,normalize(vec3(.62,.30,-.55))),0.),9.)*.55;", 1),
 ("float bev=smoothstep(.30,.90,length(abs(dFdx(n))+abs(dFdy(n))));",
  "float bev=vrl>.5?0.:smoothstep(.30,.90,length(abs(dFdx(n))+abs(dFdy(n))));", 1),
 ("uniform float orth,zoff,arm,rl,aor,gain,edg,blk,rl2,stu;",
  "uniform float orth,zoff,arm,rl,aor,gain,edg,blk,rl2,stu,vrl;", 1),
 ("for(int i=0;i<8;i++){float an=float(i)*.785398;vec2 q=p+vec2(cos(an),sin(an))*px*lw;",
  "int en=vrl>.5?0:8;for(int i=0;i<en;i++){float an=float(i)*.785398;vec2 q=p+vec2(cos(an),sin(an))*px*lw;", 1),
 ("if(has){float ao=0.;for(int i=0;i<8;i++){float an=float(i)*.785398+.3;float z2=lin(texture(td,p+vec2(cos(an),sin(an))*px*aor).r);float dz=(z-z2)/z;if(dz>.003&&dz<.10)ao+=1.-dz/.10;}base*=1.-(rl2>.5?.58*pow(ao/8.,1.35):.55*ao/8.);}",
  "if(has){float ao=0.;int an2=vrl>.5?4:8;for(int i=0;i<an2;i++){float an=float(i)*(vrl>.5?1.570796:.785398)+.3;float z2=lin(texture(td,p+vec2(cos(an),sin(an))*px*aor).r);float dz=(z-z2)/z;if(dz>.003&&dz<.10)ao+=1.-dz/.10;}base*=1.-(rl2>.5?.58*pow(ao/float(an2),1.35):.55*ao/float(an2));}", 1),
 ("gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(0,0,iw,ih);gl.drawBuffers([gl.COLOR_ATTACHMENT0,gl.COLOR_ATTACHMENT1,gl.COLOR_ATTACHMENT2]);",
  "gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(0,0,iw,ih);gl.drawBuffers((vo&&vo.vrl)?[gl.COLOR_ATTACHMENT0,gl.NONE,gl.COLOR_ATTACHMENT2]:[gl.COLOR_ATTACHMENT0,gl.COLOR_ATTACHMENT1,gl.COLOR_ATTACHMENT2]);", 1),
 ("gl.uniform1f(get('real2'),(vo&&vo.real2)?1:0);",
  "gl.uniform1f(get('real2'),(vo&&vo.real2)?1:0);gl.uniform1f(get('vrl'),(vo&&vo.vrl)?1:0);", 1),
 ("gl.uniform1f(uc('stu'),(vo&&vo.stu)?1:0);",
  "gl.uniform1f(uc('stu'),(vo&&vo.stu)?1:0);gl.uniform1f(uc('vrl'),(vo&&vo.vrl)?1:0);", 1),
 # 落ち影 (GS): PCF 16タップ→4タップ (gtap uniform、既定16=従来)
 ("uniform sampler2DShadow sm;uniform mat4 LVP;uniform vec4 gp,sp;out vec4 o;",
  "uniform sampler2DShadow sm;uniform mat4 LVP;uniform vec4 gp,sp;uniform float gtap;out vec4 o;", 1),
 ("for(int i=0;i<16;i++){float r=sqrt((float(i)+.5)/16.),an=float(i)*2.39996+rot;vec2 off=vec2(cos(an),sin(an))*r*sp.z*sp.x;s+=texture(sm,vec3(pc.xy+off,pc.z));}\n  lit=s/16.;}",
  "int gn=int(gtap+.5);for(int i=0;i<gn;i++){float r=sqrt((float(i)+.5)/gtap),an=float(i)*2.39996+rot;vec2 off=vec2(cos(an),sin(an))*r*sp.z*sp.x;s+=texture(sm,vec3(pc.xy+off,pc.z));}\n  lit=s/gtap;}", 1),
 ("AR.gU={VP:gl.getUniformLocation(AR.GS,'VP'),LVP:gl.getUniformLocation(AR.GS,'LVP'),gp:gl.getUniformLocation(AR.GS,'gp'),sp:gl.getUniformLocation(AR.GS,'sp')};",
  "AR.gU={VP:gl.getUniformLocation(AR.GS,'VP'),LVP:gl.getUniformLocation(AR.GS,'LVP'),gp:gl.getUniformLocation(AR.GS,'gp'),sp:gl.getUniformLocation(AR.GS,'sp'),gtap:gl.getUniformLocation(AR.GS,'gtap')};", 1),
 ("function arGroundPre(VP,sh){if(!sh||!AR.gready)return;",
  "function arGroundPre(VP,sh,vrl){if(!sh||!AR.gready)return;", 1),
 ("gl.useProgram(AR.GS);gl.bindVertexArray(AR.gvao);",
  "gl.useProgram(AR.GS);gl.uniform1f(AR.gU.gtap,vrl?4:16);gl.bindVertexArray(AR.gvao);", 1),
]

ARL_DEF = ("const qp=new URLSearchParams(location.search);",
           "const qp=new URLSearchParams(location.search);\nwindow.__ARL_OFF=qp.get('arl')==='0'; // AR軽量リアル (?arl=0 で従来フルリアル、A/B用)", 1)

# 通常14件: AR経路 (vo2なし) のときだけ vrl を立てる。VRは vo2 経由で従来どおり。
NORMAL_REPS = SHADER + [ARL_DEF,
 ("pre:sh?(q)=>arGroundPre(q,sh):null,",
  "pre:sh?(q)=>arGroundPre(q,sh,vo2?vo2.vrl:(AR.vm==='real'&&!window.__ARL_OFF)):null,", 1),
 ("real2:AR.vm==='real'?1:0},vo2||{}))",
  "real2:AR.vm==='real'?1:0,vrl:!vo2&&AR.vm==='real'&&!window.__ARL_OFF?1:0},vo2||{}))", 1),
]

# VRlight試作: シェーダ側は実装済み。ARフラグだけ追加 (VR経路は不変)。
VRLIGHT_REPS = [ARL_DEF,
 ("pre:sh?(q)=>arGroundPre(q,sh,vo2&&vo2.vrl):null,",
  "pre:sh?(q)=>arGroundPre(q,sh,vo2?vo2.vrl:(AR.vm==='real'&&!window.__ARL_OFF)):null,", 1),
 ("real2:AR.vm==='real'?1:0},vo2||{}))",
  "real2:AR.vm==='real'?1:0,vrl:!vo2&&AR.vm==='real'&&!window.__ARL_OFF?1:0},vo2||{}))", 1),
]

# GenevaStop×3 (旧レンダラ): uniform名・DB定数・env符号・AR呼び出しが異なる。
GENEVA_REPS = [
 ("uniform float sinv,real,real2;",
  "uniform float sinv,real,real2,vrl;", 1),
 ("if(real2<.5)return s4;float k2=k*1.9;",
  "if(real2<.5||vrl>.5)return s4;float k2=k*1.9;", 1),
 ("float hn=vnoise(w*1.35);float hn2=vnoise(w*1.35+19.7);\n    vec3 nn=normalize(n+(vec3(hn,hn2,vnoise(w*1.35+47.3))-.5)*.020);",
  "float hn=vrl>.5?.5:vnoise(w*1.35);\n    vec3 nn=vrl>.5?n:normalize(n+(vec3(hn,vnoise(w*1.35+19.7),vnoise(w*1.35+47.3))-.5)*.020);", 1),
 ("float D=a2/(3.14159*den*den);",
  "float D=vrl>.5?0.:a2/(3.14159*den*den);", 1),
 ("float spc=D*fres*max(dif,ndn)*shs*1.7*ltp.x;",
  "float spc=(vrl>.5?pow(ndh,60.)*2.2:D*1.7)*fres*max(dif,ndn)*shs*ltp.x;", 1),
 ("env+=vec3(1.25,1.18,1.05)*(pow(sb,6.)*.50+pow(sb,42.)*1.1);",
  "env+=vec3(1.25,1.18,1.05)*(pow(sb,6.)*.50+(vrl>.5?0.:pow(sb,42.)*1.1));", 1),
 ("env+=vec3(.45,.58,.85)*pow(max(dot(rv,normalize(vec3(.62,-.30,-.55))),0.),9.)*.55;",
  "env+=vrl>.5?vec3(0.):vec3(.45,.58,.85)*pow(max(dot(rv,normalize(vec3(.62,-.30,-.55))),0.),9.)*.55;", 1),
 ("float bev=smoothstep(.30,.90,length(abs(dFdx(n))+abs(dFdy(n))));",
  "float bev=vrl>.5?0.:smoothstep(.30,.90,length(abs(dFdx(n))+abs(dFdy(n))));", 1),
 ("uniform float arm,gain,edg,blk,rl,aor,rl2,stu;",
  "uniform float arm,gain,edg,blk,rl,aor,rl2,stu,vrl;", 1),
 ("for(int i=0;i<8;i++){float an=float(i)*.785398;vec2 q=p+vec2(cos(an),sin(an))*px*lw;",
  "int en=vrl>.5?0:8;for(int i=0;i<en;i++){float an=float(i)*.785398;vec2 q=p+vec2(cos(an),sin(an))*px*lw;", 1),
 ("if(has){float ao=0.;for(int i=0;i<8;i++){float an=float(i)*.785398+.3;float z2=lin(texture(td,p+vec2(cos(an),sin(an))*px*aor).r);float dz=(z-z2)/z;if(dz>.003&&dz<.10)ao+=1.-dz/.10;}base*=1.-(rl2>.5?.58*pow(ao/8.,1.35):.55*ao/8.);}",
  "if(has){float ao=0.;int an2=vrl>.5?4:8;for(int i=0;i<an2;i++){float an=float(i)*(vrl>.5?1.570796:.785398)+.3;float z2=lin(texture(td,p+vec2(cos(an),sin(an))*px*aor).r);float dz=(z-z2)/z;if(dz>.003&&dz<.10)ao+=1.-dz/.10;}base*=1.-(rl2>.5?.58*pow(ao/float(an2),1.35):.55*ao/float(an2));}", 1),
 ("gl.bindFramebuffer(gl.FRAMEBUFFER,gfb);gl.viewport(0,0,iw,ih);gl.drawBuffers(DB3);",
  "gl.bindFramebuffer(gl.FRAMEBUFFER,gfb);gl.viewport(0,0,iw,ih);gl.drawBuffers(o.vrl?[gl.COLOR_ATTACHMENT0,gl.NONE,gl.COLOR_ATTACHMENT2]:DB3);", 1),
 ("gl.uniform1f(u(prog,'real2'),o.real2?1:0);",
  "gl.uniform1f(u(prog,'real2'),o.real2?1:0);gl.uniform1f(u(prog,'vrl'),o.vrl?1:0);", 1),
 ("gl.uniform1f(u(PC,'stu'),o.stu?1:0);",
  "gl.uniform1f(u(PC,'stu'),o.stu?1:0);gl.uniform1f(u(PC,'vrl'),o.vrl?1:0);", 1),
 ("uniform sampler2DShadow sm;uniform mat4 LVP;uniform vec4 gp,sp;out vec4 o;",
  "uniform sampler2DShadow sm;uniform mat4 LVP;uniform vec4 gp,sp;uniform float gtap;out vec4 o;", 1),
 ("for(int i=0;i<16;i++){float r=sqrt((float(i)+.5)/16.),an=float(i)*2.39996+rot;vec2 off=vec2(cos(an),sin(an))*r*sp.z*sp.x;s+=texture(sm,vec3(pc.xy+off,pc.z));}\n  lit=s/16.;}",
  "int gn=int(gtap+.5);for(int i=0;i<gn;i++){float r=sqrt((float(i)+.5)/gtap),an=float(i)*2.39996+rot;vec2 off=vec2(cos(an),sin(an))*r*sp.z*sp.x;s+=texture(sm,vec3(pc.xy+off,pc.z));}\n  lit=s/gtap;}", 1),
 ("AR.gU={VP:gl.getUniformLocation(AR.GS,'VP'),LVP:gl.getUniformLocation(AR.GS,'LVP'),gp:gl.getUniformLocation(AR.GS,'gp'),sp:gl.getUniformLocation(AR.GS,'sp')};",
  "AR.gU={VP:gl.getUniformLocation(AR.GS,'VP'),LVP:gl.getUniformLocation(AR.GS,'LVP'),gp:gl.getUniformLocation(AR.GS,'gp'),sp:gl.getUniformLocation(AR.GS,'sp'),gtap:gl.getUniformLocation(AR.GS,'gtap')};", 1),
 ("function arGroundPre(VP,sh){if(!sh||!AR.gready)return;",
  "function arGroundPre(VP,sh,vrl){if(!sh||!AR.gready)return;", 1),
 ("gl.useProgram(AR.GS);gl.bindVertexArray(AR.gvao);",
  "gl.useProgram(AR.GS);gl.uniform1f(AR.gU.gtap,vrl?4:16);gl.bindVertexArray(AR.gvao);", 1),
 ARL_DEF,
 ("real2:AR.vm==='real'?1:0,bri:AR.bri,",
  "real2:AR.vm==='real'?1:0,vrl:AR.vm==='real'&&!window.__ARL_OFF?1:0,bri:AR.bri,", 1),
 ("pre:sh?(m)=>arGroundPre(m,sh):null})}}",
  "pre:sh?(m)=>arGroundPre(m,sh,AR.vm==='real'&&!window.__ARL_OFF):null})}}", 1),
]

def apply(fname, reps):
    p = root / fname
    src = p.read_text(encoding='utf-8')
    for old, new, cnt in reps:
        n = src.count(old)
        assert n == cnt, f"{fname}: count {n} != {cnt} for: {old[:90]}"
        src = src.replace(old, new)
    p.write_text(src, encoding='utf-8')
    print(fname, "ok", len(src.encode('utf-8')))

for f in NORMAL: apply(f, NORMAL_REPS)
for f in VRLIGHT: apply(f, VRLIGHT_REPS)
for f in GENEVA: apply(f, GENEVA_REPS)

# README: AR軽量リアルの注記を追記 (SSAA適応の行の直後、なければ末尾)
rp = root / 'README.md'
r = rp.read_text(encoding='utf-8')
note = "ARのリアル表示は軽量シェーディングで描画します（スマホ負荷対策。URLに `?arl=0` を付けると従来のフルリアル）。"
assert note not in r, "README already patched"
lines = r.split('\n')
for i, ln in enumerate(lines):
    if 'SSAA' in ln and '適応' in ln:
        lines.insert(i + 1, note)
        break
else:
    lines.append(note)
rp.write_text('\n'.join(lines), encoding='utf-8')
print("README.md ok")
