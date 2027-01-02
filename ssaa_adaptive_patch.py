#!/usr/bin/env python3
"""Revert SSAA always-on (real-look v2) back to adaptive SSAA.

Real-look v2 forced S=2 in normal-display real mode regardless of quality
level, the pixel cap, and the adaptive __dynSS switch. This restores the
pre-v2 adaptive condition (SSAA only at quality 高, under the pixel cap,
and until qMonitor trips __dynSS off under load) while keeping the v2 fix
that real mode can use SSAA at all (pre-v2 the real pane passed ar:true
and always got S=1). Shading, background, lighting: untouched.
AR/VR (ar without ssaa) stay S=1 as before.
"""
import pathlib
import sys

MAIN_FILES = [
    "GBC_Katsumata_Oldham.html",
    "GBC_4module_ball_loop.html",
    "GBC_4module_ball_loop_v22.html",
    "GBC_Akiyuky_Belt-Module.html",
    "GBC_Akiyuky_Cup-to-Cup.html",
    "GBC_Akiyuky_Cup-to-Cup_cupAngle.html",
    "GBC_Hiro_AlongTheRing.html",
    "GBC_Katsumata_Oldham_VR.html",
    "GBC_Katsumata_Pick-and-Release.html",
    "GBC_Katsumata_Shooter.html",
    "GBC_Rin_Ellipse.html",
    "GBC_Rin_Ellipse_VR.html",
    "Rin_Ellipse_GBC_v11_AR.html",
    "oldham-sim-palette-v2-small.html",
    # Trial file, same SSAA always-on in normal display; included for
    # consistency (flagged to the user). Remove this line to exclude it.
    "GBC_Katsumata_Oldham_VRlight.html",
]
GENEVA_FILES = [
    "GBC_Rin_GenevaStop.html",
    "GBC_Rin_GenevaStop_v15.html",
    "GBC_Rin_GenevaStop_v17.html",
]

MAIN_R = [
    (
        "const S=(vo&&vo.ssaa)?((w*2<=8192&&h*2<=8192)?2:1):((vo&&vo.ar)?1:((SSAA_ON&&window.__dynSS!==false&&w*h<1.6e6)?2:1)),iw=w*S,ih=h*S;"
        "if(vo&&vo.ssaa){window.__SSAA_S=S;window.__SSAA_W=w;window.__SSAA_H=h;window.__SSAA_IW=iw;window.__SSAA_IH=ih}ensure(iw,ih);",
        "const S=(vo&&vo.ar&&!vo.ssaa)?1:((SSAA_ON&&window.__dynSS!==false&&w*h<1.6e6)?2:1),iw=w*S,ih=h*S;"
        "if(vo&&vo.ssaa){window.__SSAA_S=S;window.__SSAA_W=w;window.__SSAA_H=h;window.__SSAA_IW=iw;window.__SSAA_IH=ih}ensure(iw,ih);",
    ),
    (
        "(window.__dynSS===false&&SSAA_ON&&!window.__REAL?' / SSAA切':'')",
        "(window.__dynSS===false&&SSAA_ON?' / SSAA切':'')",
    ),
]
GENEVA_R = [
    (
        "const S=o.ssaa?((w*2<=8192&&h*2<=8192)?2:1):(ar?1:((QP[qCur].ss&&window.__dynSS!==false&&w*h<2.4e6)?2:1)),iw=w*S,ih=h*S;"
        "if(o.ssaa){window.__SSAA_S=S;window.__SSAA_W=w;window.__SSAA_H=h;window.__SSAA_IW=iw;window.__SSAA_IH=ih}gEnsure(iw,ih);",
        "const S=(ar&&!o.ssaa)?1:((QP[qCur].ss&&window.__dynSS!==false&&w*h<2.4e6)?2:1),iw=w*S,ih=h*S;"
        "if(o.ssaa){window.__SSAA_S=S;window.__SSAA_W=w;window.__SSAA_H=h;window.__SSAA_IW=iw;window.__SSAA_IH=ih}gEnsure(iw,ih);",
    ),
    (
        "(window.__dynSS===false&&QP[qCur].ss&&!window.__REAL?' SSAA切':'')",
        "(window.__dynSS===false&&QP[qCur].ss?' SSAA切':'')",
    ),
    (
        "(window.__dynSS===false&&QP[qCur].ss&&!window.__REAL?' / SSAA切':'')",
        "(window.__dynSS===false&&QP[qCur].ss?' / SSAA切':'')",
    ),
]
README_R = [
    (
        "見た目v2で本物のレゴらしく表示し、通常表示リアルではSSAA常時ON。背景で",
        "見た目v2で本物のレゴらしく表示します。通常表示リアルのSSAAは画質設定・適応品質に従い、重いときは自動で切れます。背景で",
    ),
]


def patched(name, reps):
    p = pathlib.Path(name)
    s = p.read_text(encoding="utf-8")
    for old, new in reps:
        n = s.count(old)
        assert n == 1, f"{name}: expected exactly 1 match, got {n}: {old[:80]}..."
        s = s.replace(old, new)
    return s


def main():
    jobs = [(f, MAIN_R) for f in MAIN_FILES]
    jobs += [(f, GENEVA_R) for f in GENEVA_FILES]
    jobs += [("README.md", README_R)]
    # Validate everything in memory first; write only if all match.
    results = [(name, patched(name, reps)) for name, reps in jobs]
    for name, s in results:
        pathlib.Path(name).write_text(s, encoding="utf-8")
        print(f"patched {name}")
    print(f"done: {len(results)} files")


if __name__ == "__main__":
    sys.exit(main())
