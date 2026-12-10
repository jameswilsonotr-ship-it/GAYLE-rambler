# GAYLE Fleet Unified Branding & Multi-Target Stylesheet System

Canonical single-source-of-truth branding specification for all **GAYLE-rambler** Android APKs, PWAs, web pages, PDFs, Python Textual TUIs, and diffusion/surrealist art prompt pipelines.

## 1. Master Icon Architecture (Pirate Orca Base + Per-App Badge)
- **Master Artwork:** `branding/assets/orca_pirate_master_square.png` (cropped cleanly from `orca_pirate_master_raw.png`) — glowing neon-white line-art **killer whale (orca)** wearing a pirate tricorn hat with a skull-and-crossbones flank emblem over a dark obsidian wireframe grid.
- **Shared Base Layer (`ic_launcher_foreground.xml` / `orca_base.svg`):** Every app in the fleet shares this killer whale base silhouette inside Android's `66dp` adaptive icon safe zone (`108×108dp` viewport).
- **Per-App Differentiator Layer:** Each app receives its own corner **geometric badge shape** (`circle`, `square`, `diamond`, `triangle`, `hexagon`, `rounded_square`, `chevron`, `octagon`) and **badge accent color** from `tokens/gayle_design_tokens.json` so every icon is unmistakably part of the same fleet yet instantly distinguishable on the Pixel 11 Pro home screen.

## 2. Default Palette & Easy Per-App Swapping
- **Active Default (`vesper`):** Deep Navy `#070E1A` / `#0D1B2A` surfaces, Electric Cobalt `#0047AB` primary, Cyan `#00E5FF` / `#38BDF8` glow accents (directly matching Vesper's O-8 theme in `marmalade-tts-android`).
- **One-Flag Theme Swaps:** Switching `--theme vesper|olivia|bunny_bratts` or overriding `apps.<repo>.theme` in `tokens/gayle_design_tokens.json` recompiles every target surface automatically.

## 3. Multi-Target Token Compiler (`scripts/compile_gayle_brand.py`)
One JSON token file compiles into five target outputs:
1. **Web / PWA CSS** (`web_pwa.css` — `:root` custom properties)
2. **PDF Paged-Media CSS** (`print_pdf.css` — `@page` rules, WeasyPrint/Chromium print tokens)
3. **Python Textual TUI** (`textual.tcss` — terminal/Termux dashboards)
4. **Android Material 3** (`android_colors.xml` / `Color.kt` / `Theme.kt` + Adaptive Vector Icons)
5. **Diffusion / Surrealist Art Prompt Pack** (`diffusion_prompt_tokens.json` — exact hex palette, lighting, and motif tokens)

## 4. Bundled Prior Research & Reference Engines (`branding/research/`)
- `stylesheet_tokens_matrix.json` & `unified_tui_pdf_stylesheet_engine.py` — Vesper's `VESPER_UNIFIED_TUI_AND_PDF_CSS_MATRIX_v1.0` compiler.
- `vesper_pdf_stylesheet_router_v2.py` — Sub-Bay 19B v2.0 deterministic genre × author PDF stylesheet router.
- `marmalade_theme_and_icon_reference.md` — Forensic audit of Vesper's `ThemePreset.VESPER` and `108×108dp` O-8 adaptive vector launcher icon in `marmalade-tts-android`.
