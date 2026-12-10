#!/usr/bin/env python3
"""
Unified TUI (.tcss) & PDF (.css) Stylesheet Compiler + Environment Detector.
Resolves (Coven x User x Target Device) into paired Python Textual TCSS and W3C Paged Media PDF CSS.
Default target device is always `phone-80col` unless environment auto-detection or user flag overrides it.
"""
import argparse
import json
import os
import shutil
from pathlib import Path

MATRIX_PATH = Path(__file__).resolve().parent.parent / "assets/stylesheet_tokens_matrix.json"

def detect_device(explicit_device: str = "auto") -> str:
    if explicit_device and explicit_device != "auto":
        return explicit_device
    env_override = os.environ.get("VESPER_TARGET_DEVICE", "").strip()
    if env_override:
        return env_override
    cols = shutil.get_terminal_size(fallback=(80, 24)).columns
    if os.environ.get("TERMUX_VERSION") or cols <= 88:
        return "phone-80col"
    if cols <= 115:
        return "tablet-split"
    return "phone-80col"  # Safe phone-first default when running headless inside cloud sandboxes

def compile_stylesheets(coven: str = "Crystal", user: str = "bunny-mobile", device: str = "auto") -> dict:
    matrix = json.loads(MATRIX_PATH.read_text(encoding="utf-8"))
    dev_key = detect_device(device)
    dev = matrix["devices"].get(dev_key, matrix["devices"]["phone-80col"])
    pal = matrix["coven_palettes"].get(coven, matrix["coven_palettes"]["Crystal"])
    usr = matrix["user_overrides"].get(user, matrix["user_overrides"]["bunny-mobile"])

    tcss = f"""/* Textual TCSS: coven={coven} user={user} device={dev_key} */
Screen {{
    layout: {dev['tui_layout']};
    background: {pal['bg']};
    color: {pal['text']};
}}
Header {{
    background: {pal['primary']};
    color: #ffffff;
    text-style: bold;
}}
#sidebar {{
    display: {dev['tui_sidebar_display']};
    border-right: solid {pal['border']};
    background: {pal['surface']};
}}
DataTable {{
    background: {pal['bg']};
    color: {pal['text']};
}}
.accent-banner {{
    border-left: thick {pal['accent']};
    background: {pal['surface']};
    padding: 1 2;
}}
"""
    pdf_css = f"""/* W3C Paged Media PDF CSS: coven={coven} user={user} device={dev_key} */
:root {{
    --primary: {pal['primary']};
    --accent: {pal['accent']};
    --surface: {pal['surface']};
    --border: {pal['border']};
    --text: {pal['text']};
    --muted: {pal['muted']};
    --bg: {pal['bg']};
}}
@page {{
    size: {dev['pdf_page_size']};
    margin: {dev['pdf_margin']};
    background: var(--bg);
    @bottom-right {{
        content: "Page " counter(page) " of " counter(pages);
        font-family: 'Inter', -apple-system, sans-serif;
        font-size: 9pt;
        color: var(--muted);
    }}
}}
body {{
    font-family: 'Inter', -apple-system, sans-serif;
    font-size: {dev['body_pt']}pt;
    line-height: 1.58;
    color: var(--text);
}}
table th, table td {{
    font-size: {dev['table_pt']}pt;
}}
a {{
    color: var(--primary);
    text-decoration: {usr['link_underline']};
    overflow-wrap: anywhere;
}}
"""
    return {"resolved_device": dev_key, "coven": coven, "user": user, "textual_tcss": tcss, "pdf_css": pdf_css}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--coven", default="Crystal")
    ap.add_argument("--user", default="bunny-mobile")
    ap.add_argument("--device", default="auto")
    args = ap.parse_args()
    print(json.dumps(compile_stylesheets(args.coven, args.user, args.device), indent=2))
