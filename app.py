"""
Divya Granth - a simple library app for your spiritual books.

HOW IT WORKS
  Put a PDF file in the  books/  folder (on GitHub: Add file > Upload files).
  The app finds it on its own and shows it in the library. Nothing else to edit.

OPTIONAL
  Put your own pictures of Lord Shiva and Lord Vishnu in the  assets/  folder,
  named  shiva.png  and  vishnu.png  (or .jpg / .webp). They replace the
  built-in Trishul and Sudarshan Chakra emblems in the header.
"""
from __future__ import annotations

import base64
import math
from pathlib import Path

import pymupdf
import streamlit as st

# ---------------- Settings you can change ----------------
APP_NAME = "Divya Granth"
TAGLINE = "Spiritual books by Your Name"
MANTRA = "ॐ नमः शिवाय  •  ॐ नमो नारायणाय"
# ---------------------------------------------------------

ROOT = Path(__file__).parent
BOOKS_DIR = ROOT / "books"
ASSETS_DIR = ROOT / "assets"

st.set_page_config(page_title=APP_NAME, page_icon="🕉️", layout="wide")


# ---------------- Artwork (drawn in code, no image files needed) ----------------
def _b64(text: str) -> str:
    return base64.b64encode(text.encode("utf-8")).decode()


def swastika(x: float, y: float, s: float, color: str, width: float) -> str:
    """Hindu (right-facing) swastika with four dots, centred at x,y, arm length s."""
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
    "<svg xmlns='http://www.w3.org/2000/svg' width='160' height='160' viewBox='0 0 160 160'>"
    f"<g opacity='0.07'>{swastika(40, 40, 22, '#b4410c', 5)}"
    "<text x='120' y='135' font-size='40' text-anchor='middle' fill='#b4410c' "
    "font-family='serif'>ॐ</text></g></svg>"
)


def shiva_emblem() -> str:
    """Trishul with damaru and crescent moon."""
    return """
<svg viewBox='0 0 120 140' xmlns='http://www.w3.org/2000/svg' class='emblem'>
  <circle cx='60' cy='66' r='56' fill='#fde68a' opacity='.55'/>
  <circle cx='60' cy='66' r='46' fill='none' stroke='#f59e0b' stroke-width='1.5' stroke-dasharray='3 4'/>
  <path d='M33 18 a13 13 0 1 0 14 22 a10 10 0 1 1 -14 -22z' fill='#fffbeb' stroke='#d97706' stroke-width='1.5'/>
  <g stroke='#7c2d12' stroke-width='4.5' fill='none' stroke-linecap='round'>
    <line x1='60' y1='26' x2='60' y2='128'/>
    <path d='M60 44 C42 44 36 34 36 16'/><path d='M60 44 C78 44 84 34 84 16'/>
  </g>
  <path d='M60 8 L66 30 L54 30 Z' fill='#7c2d12'/>
  <path d='M36 8 L41 20 L31 20 Z' fill='#7c2d12'/><path d='M84 8 L89 20 L79 20 Z' fill='#7c2d12'/>
  <path d='M48 62 H72 L60 74 Z M48 86 H72 L60 74 Z' fill='#b45309' stroke='#7c2d12' stroke-width='1.5'/>
  <path d='M72 70 q10 6 4 14' stroke='#7c2d12' stroke-width='1.5' fill='none'/>
  <g stroke='#fff7ed' stroke-width='2.4' stroke-linecap='round' opacity='.9'>
    <line x1='44' y1='100' x2='76' y2='100'/><line x1='42' y1='106' x2='78' y2='106'/><line x1='44' y1='112' x2='76' y2='112'/>
  </g>
</svg>"""


def vishnu_emblem() -> str:
    """Sudarshan Chakra above a Vaishnava tilak (namam)."""
    teeth = []
    for i in range(16):
        ang = 2 * math.pi * i / 16
        ang2 = ang + 2 * math.pi / 32
        x1, y1 = 60 + 30 * math.cos(ang), 56 + 30 * math.sin(ang)
        x2, y2 = 60 + 40 * math.cos(ang2), 56 + 40 * math.sin(ang2)
        x3, y3 = 60 + 30 * math.cos(ang + 2 * math.pi / 16), 56 + 30 * math.sin(ang + 2 * math.pi / 16)
        teeth.append(f"M{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f} L{x3:.1f} {y3:.1f}")
    spokes = "".join(
        f"<line x1='60' y1='56' x2='{60 + 26 * math.cos(2 * math.pi * i / 12):.1f}' "
        f"y2='{56 + 26 * math.sin(2 * math.pi * i / 12):.1f}'/>"
        for i in range(12)
    )
    return f"""
<svg viewBox='0 0 120 140' xmlns='http://www.w3.org/2000/svg' class='emblem'>
  <circle cx='60' cy='66' r='56' fill='#fde68a' opacity='.55'/>
  <path d='{" ".join(teeth)} Z' fill='#f59e0b' stroke='#b45309' stroke-width='1.2'/>
  <circle cx='60' cy='56' r='30' fill='#fef3c7' stroke='#1e3a8a' stroke-width='4'/>
  <g stroke='#1e3a8a' stroke-width='2.2'>{spokes}</g>
  <circle cx='60' cy='56' r='8' fill='#1e3a8a'/><circle cx='60' cy='56' r='3' fill='#fbbf24'/>
  <path d='M47 102 L52 132 L68 132 L73 102' fill='none' stroke='#ffffff' stroke-width='6' stroke-linecap='round'/>
  <path d='M47 102 L52 132 L68 132 L73 102' fill='none' stroke='#94a3b8' stroke-width='1' />
  <line x1='60' y1='108' x2='60' y2='130' stroke='#dc2626' stroke-width='4' stroke-linecap='round'/>
</svg>"""


def deity(name: str, label: str, fallback_svg: str) -> str:
    """Use the user's own picture from assets/ if present, otherwise the emblem."""
    for ext, mime in (("png", "png"), ("jpg", "jpeg"), ("jpeg", "jpeg"), ("webp", "webp")):
        p = ASSETS_DIR / f"{name}.{ext}"
        if p.exists():
            data = base64.b64encode(p.read_bytes()).decode()
            return (f"<div class='deity'><img src='data:image/{mime};base64,{data}' alt='{label}'/>"
                    f"<span>{label}</span></div>")
    return f"<div class='deity'>{fallback_svg}<span>{label}</span></div>"


# ---------------- Look and feel ----------------
st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Tiro+Devanagari+Sanskrit&family=Cormorant+Garamond:wght@600;700&display=swap');
.stApp {{
  background-color:#fff6e5;
  background-image:url("data:image/svg+xml;base64,{BG_TILE}"),
    radial-gradient(circle at 50% -10%, #ffd89b 0%, #fff6e5 55%);
  background-size:160px 160px, 100% 100%;
}}
#MainMenu, footer, header[data-testid="stHeader"] {{visibility:hidden; height:0;}}
.block-container {{max-width:1100px; padding-top:1.2rem;}}
h1,h2,h3 {{font-family:'Cormorant Garamond',serif; color:#7c2d12;}}
.hero {{display:flex; align-items:center; justify-content:space-between; gap:12px;
  background:linear-gradient(135deg,#ea580c 0%,#c2410c 55%,#9a3412 100%);
  border-radius:22px; padding:18px 22px; color:#fff7ed;
  box-shadow:0 10px 30px rgba(154,52,18,.25); border:3px solid #fbbf24;}}
.hero .center {{text-align:center; flex:1;}}
.hero .om {{font-family:'Tiro Devanagari Sanskrit',serif; font-size:46px; line-height:1; color:#fde68a;}}
.hero h1 {{color:#fff7ed; margin:2px 0 0; font-size:44px; padding:0;}}
.hero p {{margin:0; opacity:.9; font-size:15px;}}
.hero .mantra {{font-family:'Tiro Devanagari Sanskrit',serif; margin-top:8px; color:#fde68a; font-size:17px;}}
.deity {{display:flex; flex-direction:column; align-items:center; width:120px;}}
.deity svg, .deity img {{width:104px; height:120px; object-fit:contain; border-radius:14px;}}
.deity span {{font-size:13px; color:#fde68a; letter-spacing:.5px;}}
.toran {{height:16px; margin:6px 0 18px; background:
  radial-gradient(circle at 10px 0, #f59e0b 7px, transparent 8px) 0 0/20px 16px repeat-x,
  radial-gradient(circle at 10px 0, #16a34a 9px, transparent 10px) 10px 0/20px 16px repeat-x;}}
.card-title {{font-family:'Cormorant Garamond',serif; font-weight:700; font-size:20px; color:#7c2d12;
  margin:6px 0 0; line-height:1.15; min-height:46px;}}
.card-meta {{font-size:13px; color:#92400e; margin-bottom:6px;}}
div[data-testid="stImage"] img {{border-radius:10px; box-shadow:0 6px 16px rgba(124,45,18,.25);
  border:2px solid #fcd34d; background:#fff;}}
.stButton>button, .stDownloadButton>button {{border-radius:999px; border:1.5px solid #c2410c;
  color:#7c2d12; background:#fff7ed; font-weight:600;}}
.stButton>button:hover, .stDownloadButton>button:hover {{background:#c2410c; color:#fff;}}
.st-key-bar div[data-testid="stHorizontalBlock"], .st-key-nav div[data-testid="stHorizontalBlock"],
.st-key-nav2 div[data-testid="stHorizontalBlock"] {{flex-wrap:nowrap !important; gap:8px; align-items:end;}}
.st-key-bar div[data-testid="stColumn"], .st-key-nav div[data-testid="stColumn"],
.st-key-nav2 div[data-testid="stColumn"] {{min-width:0 !important; width:auto !important; flex:1 1 0 !important;}}
.footer {{text-align:center; color:#92400e; margin-top:28px; font-family:'Tiro Devanagari Sanskrit',serif;}}
@media (max-width:640px) {{
  .st-key-grid div[data-testid="stHorizontalBlock"] {{flex-wrap:wrap !important; gap:12px;}}
  .st-key-grid div[data-testid="stColumn"] {{flex:0 0 calc(50% - 6px) !important; min-width:0 !important; width:calc(50% - 6px) !important;}}
  .card-title {{font-size:16px; min-height:38px;}}
  .deity {{width:64px;}} .deity svg, .deity img {{width:60px; height:70px;}} .deity span {{display:none;}}
  .hero h1 {{font-size:28px;}} .hero .om {{font-size:32px;}} .hero .mantra {{font-size:13px;}}
}}
</style>
""",
    unsafe_allow_html=True,
)


# ---------------- Reading the books folder ----------------
def list_books() -> list[Path]:
    BOOKS_DIR.mkdir(exist_ok=True)
    return sorted(BOOKS_DIR.glob("*.pdf"), key=lambda p: p.name.lower())


@st.cache_data(show_spinner=False)
def book_info(path: str, mtime: float) -> dict:
    with pymupdf.open(path) as doc:
        title = (doc.metadata or {}).get("title") or ""
        pages = doc.page_count
    if not title.strip():
        title = Path(path).stem.replace("_", " ").replace("-", " ").strip().title()
    return {"title": title, "pages": pages}


@st.cache_data(show_spinner=False, max_entries=400)
def render_page(path: str, mtime: float, page_no: int, zoom: float) -> bytes:
    with pymupdf.open(path) as doc:
        page = doc[page_no - 1]
        return page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom)).tobytes("png")


def open_book(name: str) -> None:
    st.session_state.book = name
    st.session_state.page = 1
    st.query_params["book"] = name


def close_book() -> None:
    st.session_state.book = None
    st.query_params.clear()


def step(delta: int, total: int) -> None:
    st.session_state.page = max(1, min(total, st.session_state.page + delta))


# ---------------- Screens ----------------
def header() -> None:
    st.markdown(
        f"""<div class='hero'>
  {deity('shiva', 'Lord Shiva', shiva_emblem())}
  <div class='center'><div class='om'>ॐ</div><h1>{APP_NAME}</h1><p>{TAGLINE}</p>
  <div class='mantra'>{MANTRA}</div></div>
  {deity('vishnu', 'Lord Vishnu', vishnu_emblem())}
</div><div class='toran'></div>""",
        unsafe_allow_html=True,
    )


def library(books: list[Path]) -> None:
    if not books:
        st.info("No books yet. Add a PDF file to the **books** folder and it will appear here.")
        return

    query = st.text_input("Search", placeholder="🔍  Search your books…", label_visibility="collapsed")
    items = [(p, book_info(str(p), p.stat().st_mtime)) for p in books]
    if query:
        items = [(p, i) for p, i in items if query.lower() in i["title"].lower()]
    st.markdown(f"### 📚 Library  ·  {len(items)} book{'s' if len(items) != 1 else ''}")

    per_row = 4
    grid = st.container(key="grid")
    for start in range(0, len(items), per_row):
        cols = grid.columns(per_row, gap="medium")
        for col, (p, info) in zip(cols, items[start:start + per_row]):
            with col:
                st.image(render_page(str(p), p.stat().st_mtime, 1, 0.6), width="stretch")
                st.markdown(f"<div class='card-title'>{info['title']}</div>"
                            f"<div class='card-meta'>{info['pages']} pages</div>",
                            unsafe_allow_html=True)
                st.button("📖  Read", key=f"read_{p.name}", on_click=open_book,
                          args=(p.name,), width="stretch")


def reader(path: Path) -> None:
    info = book_info(str(path), path.stat().st_mtime)
    total = info["pages"]
    st.session_state.page = max(1, min(total, st.session_state.get("page", 1)))

    with st.container(key="bar"):
        top = st.columns(2)
        top[0].button("← Library", on_click=close_book, width="stretch")
        top[1].download_button("⬇ Download", path.read_bytes(), file_name=path.name,
                               mime="application/pdf", width="stretch")
    st.markdown(f"<h2 style='text-align:center;margin:4px 0'>{info['title']}</h2>", unsafe_allow_html=True)

    page = st.session_state.page
    with st.container(key="nav"):
        nav = st.columns([1, 1.3, 1])
        nav[0].button("◀ Prev", on_click=step, args=(-1, total), disabled=page <= 1, width="stretch")
        nav[1].number_input(f"Page (of {total})", min_value=1, max_value=total, key="page")
        nav[2].button("Next ▶", on_click=step, args=(1, total), disabled=page >= total, width="stretch")

    zoom = st.session_state.get("zoom", 2.0)
    st.image(render_page(str(path), path.stat().st_mtime, st.session_state.page, zoom), width="stretch")

    with st.container(key="nav2"):
        bottom = st.columns([1, 1.3, 1])
        bottom[0].button("◀ Prev ", on_click=step, args=(-1, total), disabled=page <= 1, width="stretch")
        bottom[1].markdown(f"<p style='text-align:center;color:#92400e;margin:8px 0'>{st.session_state.page} / {total}</p>",
                           unsafe_allow_html=True)
        bottom[2].button("Next ▶ ", on_click=step, args=(1, total), disabled=page >= total, width="stretch")

    st.select_slider("Text size", options=[1.0, 1.5, 2.0, 2.5], key="zoom",
                     format_func=lambda z: {1.0: "Small", 1.5: "Medium", 2.0: "Large", 2.5: "Extra large"}[z])


# ---------------- Main ----------------
books = list_books()
names = {p.name: p for p in books}

if "book" not in st.session_state:
    wanted = st.query_params.get("book")
    st.session_state.book = wanted if wanted in names else None
    st.session_state.page = 1
st.session_state.setdefault("zoom", 2.0)

header()
if st.session_state.book in names:
    reader(names[st.session_state.book])
else:
    library(books)

st.markdown("<div class='footer'>॥ सर्वे भवन्तु सुखिनः ॥</div>", unsafe_allow_html=True)
