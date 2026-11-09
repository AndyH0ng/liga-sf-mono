# /// script
# dependencies = ["fonttools"]
# ///
"""LigaSFMono Nerd Font: 글자용 체크/엑스 기호를 SF Symbols(SF Pro Text 의 사설 영역 글리프)로 바꿉니다.

- ✓ U+2713                  ← SF Symbols 'checkmark' (U+100185), 같은 굵기
- ✔ U+2714                  ← 'checkmark', 두 단계 더 굵은 SF Pro (예: Regular → Semibold)
- ✗ U+2717, ✕ U+2715        ← SF Symbols 'xmark'     (U+100184), 같은 굵기
- ✖ U+2716, ✘ U+2718        ← 'xmark', 두 단계 더 굵은 SF Pro (예: Bold → Black)
× U+00D7(곱하기)는 그대로 둡니다. 두 기호 모두 같은 배율(체크마크 높이 = x-height × 0.97)로 줄여 SF 의 크기 비율을
유지하고, 세로 중심은 x-height × 0.62(원래 ✓ 위치)에 맞춥니다. 없는 글자(이탤릭의 ✓ 등)는 새 글리프로 추가합니다.
SF Pro 이탤릭도 기호는 똑바로 그리므로 이탤릭에도 같은 굵기의 정체 SF Pro 를 씁니다.

필요: /Library/Fonts/SF-Pro-Text-*.otf (font-sf-pro cask)
사용: uv run --script patch_checkmark.py <원본 LigaSFMono otf 폴더> <출력 폴더>
"""
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen

SF_PRO = Path("/Library/Fonts")
CHECK, XMARK = 0x100185, 0x100184
TARGETS = [(0x2713, CHECK, 0), (0x2714, CHECK, 2), (0x2717, XMARK, 0), (0x2715, XMARK, 0), (0x2716, XMARK, 2), (0x2718, XMARK, 2)]
SF_WEIGHTS = ["Ultralight", "Thin", "Light", "Regular", "Medium", "Semibold", "Bold", "Heavy", "Black"]
MONO_TO_SF = {"Light": "Light", "Regular": "Regular", "Medium": "Medium", "SemiBold": "Semibold", "Bold": "Bold"}
CHECK_HEIGHT, CENTER_Y = 0.97, 0.62


def sf_pro(mono: Path, steps: int) -> TTFont:
    w = mono.stem.split("-")[-1].removesuffix("Italic") or "Regular"
    i = min(SF_WEIGHTS.index(MONO_TO_SF[w]) + steps, len(SF_WEIGHTS) - 1)
    return TTFont(SF_PRO / f"SF-Pro-Text-{SF_WEIGHTS[i]}.otf")


def bounds(gs, name):
    bp = BoundsPen(gs)
    gs[name].draw(bp)
    return bp.bounds


def patch(src: Path, dst: Path) -> str:
    f = TTFont(src)
    cmap = f.getBestCmap()
    cff = f["CFF "].cff
    top = cff.topDictIndex[0]
    width = f.getGlyphSet()[cmap[ord("x")]].width
    xh = f["OS/2"].sxHeight
    chars = top.CharStrings
    if chars.charStringsAreIndexed:  # 읽어 온 폰트는 색인 방식이라 새 이름을 넣으려면 dict 로 바꿉니다
        chars.charStrings = {g: chars.charStringsIndex[i] for g, i in chars.charStrings.items()}
        chars.charStringsAreIndexed = False
        chars.charStringsIndex = None
    order = f.getGlyphOrder()
    log = []
    for target, symbol, steps in TARGETS:
        sf = sf_pro(src, steps)
        sgs, scm = sf.getGlyphSet(), sf.getBestCmap()
        _, cy0, _, cy1 = bounds(sgs, scm[CHECK])
        s = xh * CHECK_HEIGHT / (cy1 - cy0)          # 배율은 체크마크 높이로 정하고 엑스에도 그대로 씁니다
        x0, y0, x1, y1 = bounds(sgs, scm[symbol])
        dx = (width - (x1 - x0) * s) / 2 - x0 * s
        dy = xh * CENTER_Y - (y0 + y1) / 2 * s
        pen = T2CharStringPen(width, sgs)
        sgs[scm[symbol]].draw(TransformPen(pen, (s, 0, 0, s, dx, dy)))
        cs = pen.getCharString(private=top.Private, globalSubrs=cff.GlobalSubrs)
        name = cmap.get(target)
        if name is None:
            name = f"uni{target:04X}"
            order.append(name)
            for t in f["cmap"].tables:
                if t.isUnicode():
                    t.cmap[target] = name
            log.append(f"+{chr(target)}")
        else:
            log.append(f"~{chr(target)}")
        chars.charStrings[name] = cs
        f["hmtx"].metrics[name] = (width, round(x0 * s + dx))
    top.charset = order
    f.setGlyphOrder(order)
    f.save(dst)
    return f"{src.name:40} {' '.join(log)}"


if __name__ == "__main__":
    src_dir, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(exist_ok=True)
    for p in sorted(src_dir.glob("LigaSFMonoNerdFont-*.otf")):
        print(patch(p, out / p.name))
