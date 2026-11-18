# LigaSFMono Nerd Font (private)

SF Mono with ligatures assembled from SF Mono's own glyphs, the full Nerd Fonts glyph set,
and the common Nerd icons redrawn from SF Symbols. Built locally from Apple fonts.

**Keep this repository private.** SF Mono and SF Symbols are licensed by Apple; the built
fonts must not be redistributed. The fonts are attached to private releases and installed with
`brew install --cask andyh0ng/tap/font-liga-sf-mono-nerd-font` (needs `HOMEBREW_GITHUB_API_TOKEN`,
e.g. `export HOMEBREW_GITHUB_API_TOKEN=$(gh auth token)`).

## Build

| Step | Script |
|---|---|
| 1. Ligatures (33, built from SF Mono glyphs) | `build/sf_ligatures.py` via `fontforge -lang=py -script` |
| 2. Nerd Fonts glyphs | Nerd Fonts `font-patcher --complete` (v3.4.0) |
| 3. SF Symbols icons (weight +1, 1.5-cell box) | `build/symbol_svg.swift` → SVG, then `build/overlay_sfsymbols.py` with `build/icon_map.tsv` |
| 4. Text check/x marks from SF Symbols (v1.0.1, ✔ since v1.0.2) | `uv run --script build/patch_checkmark.py <in> <out>` |

Step 4 replaces ✓ (U+2713) with SF Symbols `checkmark` and ✗ ✕ (U+2717, U+2715) with `xmark` at the
same weight, ✔ (U+2714) with `checkmark` and ✖ ✘ (U+2716, U+2718) with `xmark` two weights heavier, and adds them to the italic faces,
which had none. × (U+00D7) stays SF Mono's. The symbols come from the private-use glyphs of
`/Library/Fonts/SF-Pro-Text-*.otf` (`font-sf-pro` cask): `checkmark` U+100185, `xmark` U+100184.
v1.0.1 is v1.0.0 with step 4 applied; v1.0.2 adds ✔, which v1.0.1 left to the fallback font.
Check outlines scale proportionally with at least 5% side bearings on each side of the cell,
keeping their existing vertical center. X outlines match the width, height and baseline placement of SF Mono ✗.
Monospace advances, × and the Nerd Font icons are preserved.

The scripts for steps 1–3 were never committed (a global gitignore excluded `build/`; `.gitignore` now
re-includes it) and are lost; rebuild from v1.0.0's fonts until
they are rewritten. `build/build.sh` runs steps 2–3; it still points at the original scratch paths, so adjust the
variables at the top before reusing it. Inputs: `/Library/Fonts/SF-Mono-*.otf` (`font-sf-mono` cask),
`fontforge`, Nerd Fonts `FontPatcher.zip` and `glyphnames.json`.

## Release

```bash
(cd dist && zip -X ../LigaSFMonoNerdFont.zip LigaSFMonoNerdFont-*.otf)
gh release create vX.Y.Z LigaSFMonoNerdFont.zip
# then update version, sha256 and the asset id in andyh0ng/homebrew-tap Casks/font-liga-sf-mono-nerd-font.rb
```
