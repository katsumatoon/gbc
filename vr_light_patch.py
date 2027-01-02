#!/usr/bin/env python3
# VR軽量リアル試作パッチ: VR+リアルON時のみ軽いシェーディング経路を使う。
# vrl フラグ (uniform/vo.vrl) が 0 の通常表示・AR・VRリアルOFF は従来と同一動作。
# ?vrl=0 で従来のフルリアルに戻せる (A/B比較用)。
import sys, pathlib
src = pathlib.Path(sys.argv[1]).read_text(encoding='utf-8')
out = sys.argv[2]
reps = [
 # --- GFS (ジオメトリ): vrl uniform 追加 ---
 ("uniform float sinv,real,wht,real2;",
  "uniform float sinv,real,wht,real2,vrl;", 1),
 # 影PCF 9タップ→4タップ
 ("if(real2<.5)return s4;float k2=k*1.9;",
  "if(real2<.5||vrl>.5)return s4;float k2=k*1.9;", 1),
 # 微細質感ノイズ (vnoise×3) を切る
 ("float hn=vnoise(w*1.35);float hn2=vnoise(w*1.35+19.7);\n    vec3 nn=normalize(n+(vec3(hn,hn2,vnoise(w*1.35+47.3))-.5)*.020);",
  "float hn=vrl>.5?.5:vnoise(w*1.35);\n    vec3 nn=vrl>.5?n:normalize(n+(vec3(hn,vnoise(w*1.35+19.7),vnoise(w*1.35+47.3))-.5)*.020);", 1),
 # GGX D項を切ってBlinn-Phong相当に
 ("float D=a2/(3.14159*den*den);",
  "float D=vrl>.5?0.:a2/(3.14159*den*den);", 1),
 ("float spc=D*fres*max(dif,ndn)*shs*1.7*ltp.x;",
  "float spc=(vrl>.5?pow(ndh,60.)*2.2:D*1.7)*fres*max(dif,ndn)*shs*ltp.x;", 1),
 # 環境反射の鋭い窓光・青窓を切る (グラデーション+柔らかい窓光は残す)
 ("env+=vec3(1.25,1.18,1.05)*(pow(sb,6.)*.50+pow(sb,42.)*1.1);",
  "env+=vec3(1.25,1.18,1.05)*(pow(sb,6.)*.50+(vrl>.5?0.:pow(sb,42.)*1.1));", 1),
 ("env+=vec3(.45,.58,.85)*pow(max(dot(rv,normalize(vec3(.62,.30,-.55))),0.),9.)*.55;",
  "env+=vrl>.5?vec3(0.):vec3(.45,.58,.85)*pow(max(dot(rv,normalize(vec3(.62,.30,-.55))),0.),9.)*.55;", 1),
 # 面取り風ハイライト (法線微分) を切る。リムは残す
 ("float bev=smoothstep(.30,.90,length(abs(dFdx(n))+abs(dFdy(n))));",
  "float bev=vrl>.5?0.:smoothstep(.30,.90,length(abs(dFdx(n))+abs(dFdy(n))));", 1),
 # --- 合成パス C: vrl uniform 追加 ---
 ("uniform float orth,zoff,arm,rl,aor,gain,edg,blk,rl2,stu;",
  "uniform float orth,zoff,arm,rl,aor,gain,edg,blk,rl2,stu,vrl;", 1),
 # エッジ検出 8タップ×3テクスチャを切る (real2では e*=.05 でほぼ不可視)
 ("for(int i=0;i<8;i++){float an=float(i)*.785398;vec2 q=p+vec2(cos(an),sin(an))*px*lw;",
  "int en=vrl>.5?0:8;for(int i=0;i<en;i++){float an=float(i)*.785398;vec2 q=p+vec2(cos(an),sin(an))*px*lw;", 1),
 # AO 8タップ→4タップ
 ("if(has){float ao=0.;for(int i=0;i<8;i++){float an=float(i)*.785398+.3;float z2=lin(texture(td,p+vec2(cos(an),sin(an))*px*aor).r);float dz=(z-z2)/z;if(dz>.003&&dz<.10)ao+=1.-dz/.10;}base*=1.-(rl2>.5?.58*pow(ao/8.,1.35):.55*ao/8.);}",
  "if(has){float ao=0.;int an2=vrl>.5?4:8;for(int i=0;i<an2;i++){float an=float(i)*(vrl>.5?1.570796:.785398)+.3;float z2=lin(texture(td,p+vec2(cos(an),sin(an))*px*aor).r);float dz=(z-z2)/z;if(dz>.003&&dz<.10)ao+=1.-dz/.10;}base*=1.-(rl2>.5?.58*pow(ao/float(an2),1.35):.55*ao/float(an2));}", 1),
 # --- LGM.render: vrl uniform 設定 + MRT o1 (エッジ用) 書き込み省略 ---
 ("gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(0,0,iw,ih);gl.drawBuffers([gl.COLOR_ATTACHMENT0,gl.COLOR_ATTACHMENT1,gl.COLOR_ATTACHMENT2]);",
  "gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(0,0,iw,ih);gl.drawBuffers((vo&&vo.vrl)?[gl.COLOR_ATTACHMENT0,gl.NONE,gl.COLOR_ATTACHMENT2]:[gl.COLOR_ATTACHMENT0,gl.COLOR_ATTACHMENT1,gl.COLOR_ATTACHMENT2]);", 1),
 ("gl.uniform1f(get('real2'),(vo&&vo.real2)?1:0);",
  "gl.uniform1f(get('real2'),(vo&&vo.real2)?1:0);gl.uniform1f(get('vrl'),(vo&&vo.vrl)?1:0);", 1),
 ("gl.uniform1f(uc('stu'),(vo&&vo.stu)?1:0);",
  "gl.uniform1f(uc('stu'),(vo&&vo.stu)?1:0);gl.uniform1f(uc('vrl'),(vo&&vo.vrl)?1:0);", 1),
 # --- 落ち影 (GS): PCF 16タップ→4タップ (gtap uniform、既定16=従来) ---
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
 ("pre:sh?(q)=>arGroundPre(q,sh):null,",
  "pre:sh?(q)=>arGroundPre(q,sh,vo2&&vo2.vrl):null,", 1),
 # --- VR経路だけ vrl を立てる (?vrl=0 で従来フル) ---
 ("const VR_BG=[.10,.13,.22];",
  "const VR_BG=[.10,.13,.22];\nwindow.__VRL_OFF=qp.get('vrl')==='0'; // VR軽量リアル (?vrl=0 で従来フルリアル、A/B用)", 1),
 ("VR.real?{real2:1,aor:9,bri:1}:{opaque:true,bg:VR_BG});",
  "VR.real?{real2:1,aor:9,bri:1,vrl:window.__VRL_OFF?0:1}:{opaque:true,bg:VR_BG});", 2),
]
for old, new, cnt in reps:
    n = src.count(old)
    assert n == cnt, f"count {n} != {cnt} for: {old[:80]}"
    src = src.replace(old, new)
pathlib.Path(out).write_text(src, encoding='utf-8')
print("patched ok, bytes", len(src.encode('utf-8')))
