# Slide fonts (bundled so the deck renders identically on macOS and Linux)

- `IBMPlexSansThai-*.ttf`: IBM Plex Sans Thai (Thai + Latin subsets merged), SIL Open Font License 1.1 (`OFL-IBM-Plex.txt`).
- `IBMPlexMono-*.ttf`: IBM Plex Mono (Latin), SIL Open Font License 1.1.
- `SGSymbols-*.ttf`: subset of DejaVu Sans (₂ → ↔ ≥ ✓ ✗ ± ′) for glyphs Plex lacks. DejaVu/Bitstream Vera license (free to redistribute).

Used by `scripts/build_slides_pdf.py` (CSS @font-face) and `scripts/generate_charts.py` (Matplotlib).
