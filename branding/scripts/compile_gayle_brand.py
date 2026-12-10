#!/usr/bin/env python3
"""Compile GAYLE unified design tokens into Web/PWA CSS, PDF Paged-Media CSS,
Python Textual TCSS, Android Material 3 XML/Kotlin, and Diffusion prompt packs."""
import argparse
import json
from pathlib import Path

TOKENS_PATH = Path(__file__).resolve().parent.parent / "tokens" / "gayle_design_tokens.json"


def compile_all(theme_name: str = "vesper", app_name: str = "GAYLE-rambler-burble", out_dir: Path | None = None):
    data = json.loads(TOKENS_PATH.read_text(encoding="utf-8"))
    app = data["apps"].get(app_name, {"label": app_name, "theme": theme_name, "badge_shape": "circle", "badge_color": "#00E5FF"})
    tkey = theme_name or app.get("theme", data["default_theme"])
    t = data["themes"][tkey]
    badge_color = app.get("badge_color", t["accent"])
    badge_shape = app.get("badge_shape", "circle")

    web_css = f"""/* GAYLE Unified Web/PWA CSS — theme={tkey} app={app_name} */
:root {{
  --gayle-bg: {t['bg']};
  --gayle-surface: {t['surface']};
  --gayle-surface-variant: {t['surface_variant']};
  --gayle-primary: {t['primary']};
  --gayle-accent: {t['accent']};
  --gayle-accent-soft: {t['accent_soft']};
  --gayle-text: {t['text']};
  --gayle-muted: {t['muted']};
  --gayle-border: {t['border']};
  --gayle-badge-color: {badge_color};
}}
body {{
  background: var(--gayle-bg);
  color: var(--gayle-text);
  font-family: 'Inter', system-ui, -apple-system, sans-serif;
}}
"""

    pdf_css = f"""/* GAYLE Unified PDF Paged-Media CSS — theme={tkey} */
@page {{
  size: A4 portrait;
  margin: 16mm 14mm 18mm;
  @bottom-right {{ content: "Page " counter(page) " of " counter(pages); font-size: 9pt; color: {t['muted']}; }}
}}
:root {{
  --primary: {t['primary']};
  --accent: {t['accent']};
  --border: {t['border']};
  --text: #0f172a;
}}
body {{ font-family: 'Inter', -apple-system, sans-serif; font-size: 11pt; line-height: 1.55; color: var(--text); }}
h1, h2 {{ color: var(--primary); }}
"""

    tcss = f"""/* GAYLE Unified Textual TCSS — theme={tkey} */
Screen {{ background: {t['bg']}; color: {t['text']}; }}
Header {{ background: {t['primary']}; color: #ffffff; text-style: bold; }}
.panel {{ background: {t['surface']}; border: solid {t['border']}; }}
.badge {{ color: {badge_color}; text-style: bold; }}
"""

    android_colors_xml = f"""<?xml version="1.0" encoding="utf-8"?>
<!-- Auto-generated from gayle_design_tokens.json (theme={tkey}, app={app_name}, badge={badge_shape}) -->
<resources>
    <color name="gayle_bg">{t['bg']}</color>
    <color name="gayle_surface">{t['surface']}</color>
    <color name="gayle_primary">{t['primary']}</color>
    <color name="gayle_accent">{t['accent']}</color>
    <color name="gayle_text">{t['text']}</color>
    <color name="gayle_badge">{badge_color}</color>
</resources>
"""

    diffusion_pack = {
        "app": app_name,
        "theme": tkey,
        "badge_shape": badge_shape,
        "badge_color": badge_color,
        "palette_hex": [t["bg"], t["surface"], t["primary"], t["accent"], badge_color],
        "prompt_fragment": f"{t['diffusion_style_fragment']}, {badge_shape} geometric insignia glowing in {badge_color}",
    }

    outputs = {
        "web_pwa.css": web_css,
        "print_pdf.css": pdf_css,
        "textual.tcss": tcss,
        "android_colors.xml": android_colors_xml,
        "diffusion_prompt_tokens.json": json.dumps(diffusion_pack, indent=2),
    }
    if out_dir:
        out_dir.mkdir(parents=True, exist_ok=True)
        for fname, content in outputs.items():
            (out_dir / fname).write_text(content, encoding="utf-8")
    return outputs


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--theme", default="vesper")
    ap.add_argument("--app", default="GAYLE-rambler-burble")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    out_p = Path(args.out) if args.out else None
    res = compile_all(args.theme, args.app, out_p)
    print(f"Compiled {len(res)} targets for theme={args.theme} app={args.app}" + (f" -> {out_p}" if out_p else ""))
