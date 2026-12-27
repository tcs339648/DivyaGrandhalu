"""
Telugu Books - a personal Streamlit library for PDFs stored on GitHub.

HOW IT WORKS
  1. Upload PDF files into `books/` on GitHub (Add file -> Upload files).
  2. Streamlit Community Cloud syncs the repo and displays them automatically.
  3. Built-in SVG emblems are used by default (no images required).
"""
from __future__ import annotations

import base64
import math
from pathlib import Path

import pymupdf
import streamlit as st

# ---------------- Settings you can change ----------------
APP_NAME = "Telugu Books"
AUTHOR_NAME = ""
TAGLINE = f"Your Pocket Library of Telugu Books"
MANTRA = "Simple to Open, Impossible to put down"
# ---------------------------------------------------------

ROOT = Path(__file__).parent
BOOKS_DIR = ROOT / "books"
ASSETS_DIR = ROOT / "assets"

st.set_page_config(page_title=APP_NAME, page_icon="📜", layout="wide")


def _b64(text: str) -> str:
    return base64.b64encode(text.encode("utf-8")).decode()


def swastika(x: float, y: float, s: float, color: str, width: float) -> str:
    """Right-facing auspicious motif with four dots."""
    a = s
    d = s * 0.5
    return (
        f"<g stroke='{color}' stroke-width='{width}' fill='none' stroke-linecap='square'>"
        f"<path d='M{x} {y-a} V{y+a} M{x-a} {y} H{x+a} "
        f"M{x} {y-a} H{x+a} M{x+a} {y} V{y+a} M{x} {y+a} H{x-a} M{x-a} {y} V{y-a}'/></g>"
        f"<g fill='{color}'>"
        f"<circle cx='{x+d}' cy='{y-d}' r='{width*0.8}'/><circle cx='{x+d}' cy='{y+d}' r='{width*0.8}'/>"
        f"<circle cx='{x-d}' cy='{y+d}' r='{width*0.8}'/><circle cx='{x-d}' cy='{y-d}' r='{width*0.8}'/></g>"
    )


BG_TILE = _b64(
    "<svg xmlns='http://www.w3.org/2000/svg' width='180' height='180' viewBox='0 0 180 180'>"
    f"<g opacity='0.045'>{swastika(45, 45, 18, '#6b3416', 3.5)}"
    "<text x='135' y='145' font-size='34' text-anchor='middle' fill='#6b3416' "
    "font-family='serif'>ॐ</text></g></svg>"
)


def shiva_emblem() -> str:
    return """
<svg viewBox='0 0 120 140' xmlns='http://www.w3.org/2000/svg' class='emblem'>
  <circle cx='60' cy='68' r='52' fill='#f3e5c2' opacity='.65'/>
  <circle cx='60' cy='68' r='44' fill='none' stroke='#b88b3a' stroke-width='1.2' stroke-dasharray='3 4'/>
  <path d='M33 20 a13 13 0 1 0 14 22 a10 10 0 1 1 -14 -22z' fill='#fbf6ea' stroke='#9a6b26' stroke-width='1.4'/>
  <g stroke='#5c2810' stroke-width='4' fill='none' stroke-linecap='round'>
    <line x1='60' y1='28' x2='60' y2='126'/>
    <path d='M60 46 C43 46 37 36 37 18'/><path d='M60 46 C77 46 83 36 83 18'/>
  </g>
  <path d='M60 10 L65 31 L55 31 Z' fill='#5c2810'/>
  <path d='M37 10 L41 21 L33 21 Z' fill='#5c2810'/><path d='M83 10 L87 21 L79 21 Z' fill='#5c2810'/>
  <path d='M49 64 H71 L60 75 Z M49 86 H71 L60 75 Z' fill='#b88b3a' stroke='#5c2810' stroke-width='1.3'/>
</svg>"""


def vishnu_emblem() -> str:
    teeth = []
    for i in range(16):
        ang = 2 * math.pi * i / 16
        ang2 = ang + 2 * math.pi / 32
        x1, y1 = 60 + 29 * math.cos(ang), 58 + 29 * math.sin(ang)
        x2, y2 = 60 + 39 * math.cos(ang2), 58 + 39 * math.sin(ang2)
        x3, y3 = 60 + 29 * math.cos(ang + 2 * math.pi / 16), 58 + 29 * math.sin(ang + 2 * math.pi / 16)
        teeth.append(f"M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f} L{x3:.1f} {y3:.1f}")
    spokes = "".join(
        f"<line x1='60' y1='58' x2='{60 + 25 * math.cos(2 * math.pi * i / 12):.1f}' "
        f"y2='{58 + 25 * math.sin(2 * math.pi * i / 12):.1f}'/>"
        for i in range(12)
    )
    return f"""
<svg viewBox='0 0 120 140' xmlns='http://www.w3.org/2000/svg' class='emblem'>
  <circle cx='60' cy='68' r='52' fill='#f3e5c2' opacity='.65'/>
  <path d='{" ".join(teeth)} Z' fill='#c5963e' stroke='#7c4d12' stroke-width='1.1'/>
  <circle cx='60' cy='58' r='29' fill='#fbf6ea' stroke='#263b66' stroke-width='3.5'/>
  <g stroke='#263b66' stroke-width='2'>{spokes}</g>
  <circle cx='60' cy='58' r='7.5' fill='#263b66'/><circle cx='60' cy='58' r='2.8' fill='#e5be6b'/>
  <path d='M48 103 L53 130 L67 130 L72 103' fill='none' stroke='#fbf6ea' stroke-width='5.5' stroke-linecap='round'/>
  <path d='M48 103 L53 130 L67 130 L72 103' fill='none' stroke='#8d7b68' stroke-width='1'/>
  <line x1='60' y1='109' x2='60' y2='128' stroke='#a8322d' stroke-width='3.6' stroke-linecap='round'/>
</svg>"""


def deity(name: str, label: str, fallback_svg: str) -> str:
    # Always uses built-in SVG emblems unless you explicitly add files to assets/
    for ext, mime in (("png", "png"), ("jpg", "jpeg"), ("jpeg", "jpeg"), ("webp", "webp")):
        p = ASSETS_DIR / f"{name}.{ext}"
        if p.exists():
            data = base64.b64encode(p.read_bytes()).decode()
            return (
                f"<div class='deity'><img src='data:image/{mime};base64,{data}' alt='{label}'/>"
                f"<span>{label}</span></div>"
            )
    return f"<div class='deity'>{fallback_svg}<span>{label}</span></div>"


st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;0,700;1,600&family=Newsreader:opsz,wght@6..72,400;6..72,500&family=Tiro+Devanagari+Sanskrit&display=swap');

:root {{
  --paper: #f6f0e2;
  --paper-card: #fcf9f2;
  --ink: #3e2212;
  --ink-muted: #75533b;
  --accent: #8c3b19;
  --gold: #c2984b;
}}

.stApp {{
  background-color: var(--paper);
  background-image:
    url("data:image/svg+xml;base64,{BG_TILE}"),
    radial-gradient(ellipse at 50% 0%, rgba(217, 179, 115, 0.22) 0%, transparent 62%);
  background-size: 180px 180px, 100% 100%;
  color: var(--ink);
  font-family: 'Newsreader', Georgia, serif;
}}

#MainMenu, footer, header[data-testid="stHeader"] {{ visibility: hidden; height: 0; }}
.block-container {{ max-width: 1120px; padding-top: 1.4rem; padding-bottom: 2.5rem; }}

h1, h2, h3 {{
  font-family: 'Cormorant Garamond', Georgia, serif;
  color: var(--ink);
  letter-spacing: 0.01em;
}}

.hero {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap:
