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

`build/build.sh` runs steps 2–3; it still points at the original scratch paths, so adjust the
variables at the top before reusing it. Inputs: `/Library/Fonts/SF-Mono-*.otf` (`font-sf-mono` cask),
`fontforge`, Nerd Fonts `FontPatcher.zip` and `glyphnames.json`.

## Release

```bash
(cd dist && zip -X ../LigaSFMonoNerdFont.zip LigaSFMonoNerdFont-*.otf)
gh release create vX.Y.Z LigaSFMonoNerdFont.zip
# then update version, sha256 and the asset id in andyh0ng/homebrew-tap Casks/font-liga-sf-mono-nerd-font.rb
```
