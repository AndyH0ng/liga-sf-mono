# /// script
# dependencies = ["fonttools"]
# ///
"""LigaSFMono Nerd Font: 글자용 체크/엑스 기호를 SF Symbols(SF Pro Text 의 사설 영역 글리프)로 바꿉니다.

- ✓ U+2713                  ← SF Symbols 'checkmark' (U+100185), 같은 굵기
- ✔ U+2714                  ← 'checkmark', 두 단계 더 굵은 SF Pro (예: Regular → Semibold)
- ✗ U+2717, ✕ U+2715        ← SF Symbols 'xmark'     (U+100184), 같은 굵기
- ✖ U+2716, ✘ U+2718        ← 'xmark', 두 단계 더 굵은 SF Pro (예: Bold → Black)
✓·✔는 원래 비율과 세로 중심을 유지하며, SF Mono ✓ 너비를 기준으로 좌우에 최소 5% 여백을 둡니다.
✕·✖·✗·✘는 같은 굵기의 SF Mono ✗ 폭, 높이, 기준선 위치에 맞춥니다.
× U+00D7(곱하기)와 별도로 크기가 지정된 Nerd Font 아이콘은 그대로 둡니다.
없는 글자(이탤릭의 ✓ 등)는 새 글리프로 추가합니다.
SF Pro 이탤릭도 기호는 똑바로 그리므로 이탤릭에도 같은 굵기의 정체 SF Pro 를 씁니다.

필요: /Library/Fonts/SF-Pro-Text-*.otf 및 SF-Mono-*.otf
사용: uv run --script patch_checkmark.py <원본 LigaSFMono otf 폴더> <출력 폴더>
"""
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen

APPLE_FONTS = Path("/Library/Fonts")
CHECK, XMARK = 0x100185, 0x100184
REFERENCE_MARKS = {CHECK: 0x2713, XMARK: 0x2717}
TARGETS = [(0x2713, CHECK, 0), (0x2714, CHECK, 2), (0x2717, XMARK, 0), (0x2715, XMARK, 0), (0x2716, XMARK, 2), (0x2718, XMARK, 2)]
SF_WEIGHTS = ["Ultralight", "Thin", "Light", "Regular", "Medium", "Semibold", "Bold", "Heavy", "Black"]
MONO_TO_SF = {"Light": "Light", "Regular": "Regular", "Medium": "Medium", "SemiBold": "Semibold", "Bold": "Bold"}


def sf_pro(weight: str, steps: int) -> TTFont:
    i = min(SF_WEIGHTS.index(weight) + steps, len(SF_WEIGHTS) - 1)
    return TTFont(APPLE_FONTS / f"SF-Pro-Text-{SF_WEIGHTS[i]}.otf")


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
    check_center = f["OS/2"].sxHeight * 0.62
    face = src.stem.split("-")[-1].removesuffix("Italic") or "Regular"
    weight = MONO_TO_SF[face]
    with TTFont(APPLE_FONTS / f"SF-Mono-{weight}.otf") as reference:
        ref_glyphs, ref_cmap = reference.getGlyphSet(), reference.getBestCmap()
        unit = f["head"].unitsPerEm / reference["head"].unitsPerEm
        reference_bounds = {
            symbol: tuple(coord * unit for coord in bounds(ref_glyphs, ref_cmap[codepoint]))
            for symbol, codepoint in REFERENCE_MARKS.items()
        }
    chars = top.CharStrings
    if chars.charStringsAreIndexed:  # 읽어 온 폰트는 색인 방식이라 새 이름을 넣으려면 dict 로 바꿉니다
        chars.charStrings = {g: chars.charStringsIndex[i] for g, i in chars.charStrings.items()}
        chars.charStringsAreIndexed = False
        chars.charStringsIndex = None
    order = f.getGlyphOrder()
    log = []
    for target, symbol, steps in TARGETS:
        rx0, ry0, rx1, ry1 = reference_bounds[symbol]
        with sf_pro(weight, steps) as sf:
            sgs, scm = sf.getGlyphSet(), sf.getBestCmap()
            symbol_glyph = scm[symbol]
            x0, y0, x1, y1 = bounds(sgs, symbol_glyph)
            left = (width - (rx1 - rx0)) / 2
            if symbol == CHECK:
                left = max(left, width * 0.05)
                sx = sy = (width - 2 * left) / (x1 - x0)
                dy = check_center - (y0 + y1) / 2 * sy
            else:
                sx = (rx1 - rx0) / (x1 - x0)
                sy = (ry1 - ry0) / (y1 - y0)
                dy = ry0 - y0 * sy
            dx = left - x0 * sx
            pen = T2CharStringPen(width, sgs)
            sgs[symbol_glyph].draw(TransformPen(pen, (sx, 0, 0, sy, dx, dy)))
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
        f["hmtx"].metrics[name] = (width, round(left))
    top.charset = order
    f.setGlyphOrder(order)
    f.save(dst)
    return f"{src.name:40} {' '.join(log)}"


if __name__ == "__main__":
    src_dir, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(exist_ok=True)
    for p in sorted(src_dir.glob("LigaSFMonoNerdFont-*.otf")):
        print(patch(p, out / p.name))
