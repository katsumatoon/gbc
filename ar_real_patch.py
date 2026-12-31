import pathlib
root = pathlib.Path(".")
targets = [
 "GBC_4module_ball_loop.html","GBC_4module_ball_loop_v22.html",
 "GBC_Akiyuky_Belt-Module.html","GBC_Akiyuky_Cup-to-Cup.html",
 "GBC_Akiyuky_Cup-to-Cup_cupAngle.html","GBC_Hiro_AlongTheRing.html",
 "GBC_Katsumata_Oldham.html","GBC_Katsumata_Oldham_VR.html",
 "GBC_Katsumata_Pick-and-Release.html","GBC_Rin_Ellipse.html",
 "GBC_Rin_Ellipse_VR.html","Rin_Ellipse_GBC_v11_AR.html",
 "oldham-sim-palette-v2-small.html",
]
for f in targets:
    p = root / f
    s = p.read_text(); orig = s; log = []
    def rep(old, new, n=1, label=""):
        global s
        c = s.count(old)
        assert c >= n, (f, label, c, old[:80])
        s = s.replace(old, new, n); log.append(f"{label}x{n}")
    lines = s.split("\n"); cnt = 0
    for i, l in enumerate(lines):
        if ('id="armode0"' in l or 'id="arlmode"' in l) and 'value="real"' not in l:
            assert '<option value="lego" selected>LEGO説明書風</option>' in l, (f, l[:120])
            lines[i] = l.replace('<option value="lego" selected>LEGO説明書風</option>',
              '<option value="lego" selected>LEGO説明書風</option><option value="real">✨リアル</option>')
            cnt += 1
    assert cnt >= 1, (f, "armode option", cnt); s = "\n".join(lines); log.append(f"optionx{cnt}")
    if "aor:5,bri:AR.bri,vm:AR.vm}" in s:
        rep("aor:5,bri:AR.bri,vm:AR.vm}",
            "aor:AR.vm==='real'?7:5,bri:AR.bri,vm:AR.vm==='real'?'lego':AR.vm,real2:AR.vm==='real'?1:0}", 1, "arDrawScene")
    else:
        rep("vm:AR.vm,bri:AR.bri,",
            "vm:AR.vm==='real'?'lego':AR.vm,real2:AR.vm==='real'?1:0,bri:AR.bri,", 1, "genevaAR")
    rep("if(AR.real&&!AR.noSh)", "if((AR.real||AR.vm==='real')&&!AR.noSh)", 1, "shadowForce")
    rep("const _lv=(window.__REAL&&window.__ltVec)?window.__ltVec():AR_LIGHT;",
        "const _lv=((window.__REAL||AR.vm==='real')&&window.__ltVec)?window.__ltVec():AR_LIGHT;", 1, "ltVec")
    rep(".55*(window.__REAL&&window.__LT?Math.min(1.4,Math.max(0,window.__LT.shadow)):1)",
        ".55*(((window.__REAL||AR.vm==='real')&&window.__LT)?Math.min(1.4,Math.max(0,window.__LT.shadow)):1)", 1, "ltShadow")
    if "$('arcfg').classList.toggle('open')" in s and 'id="armode0"' in s:
        rep("$('arcfg').classList.toggle('open')",
            "if(window.__REAL&&$('armode0'))$('armode0').value='real';$('arcfg').classList.toggle('open')", 1, "syncCfg")
    else:
        rep("AR.real=$('arreal').checked;$('arlreal').checked=AR.real;",
            "AR.real=$('arreal').checked;$('arlreal').checked=AR.real;AR.vm=window.__REAL?'real':'lego';", 1, "syncStart")
    rep("float vig=1.-.20*smoothstep", "float vig=arm>.5?1.:1.-.20*smoothstep", 1, "vig")
    c = s.count("影つき・ややリアル"); assert c >= 1, (f, "label", c)
    s = s.replace("影つき・ややリアル（おすすめ）", "影つき（おすすめ）").replace("影つき・ややリアル", "影つき")
    log.append(f"labelx{c}")
    assert s != orig
    p.write_text(s)
    print(f, " ".join(log), len(s) - len(orig))
print("OK", len(targets))
