"""
Telugu Books - a personal Streamlit library for PDFs stored on GitHub.

HOW IT WORKS
  1. Upload PDF files into `books/` on GitHub (Add file -> Upload files).
  2. Streamlit Community Cloud syncs the repo and displays them automatically.
  3. Header images: looks for `Telugu.JPG` / `Telugu2.JPG` in the repo root
     (or `assets/`), falling back to built-in SVG emblems if missing.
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
TAGLINE = "Your Pocket Library of Telugu Books"
MANTRA = "Simple to Open, Impossible to put down"
LEFT_IMAGE_STEM = "Telugu"
RIGHT_IMAGE_STEM = "Telugu2"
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


def _find_image(stem: str) -> Path | None:
    """Find `<stem>.{jpg,jpeg,png,webp}` case-insensitively in repo root or assets/."""
    exts = ("jpg", "jpeg", "png", "webp")
    search_dirs = (ROOT, ASSETS_DIR)
    for folder in search_dirs:
        if not folder.exists():
            continue
        for ext in exts:
            for candidate in (f"{stem}.{ext}", f"{stem}.{ext.upper()}", f"{stem.lower()}.{ext}"):
                p = folder / candidate
                if p.is_file():
                    return p
        for p in sorted(folder.iterdir()):
            if p.is_file() and p.stem.lower() == stem.lower():
                if p.suffix.lower().lstrip(".") in exts:
                    return p
    return None


@st.cache_data(show_spinner=False)
def _image_data_uri(path_str: str, mtime: float, size: int) -> str:
    p = Path(path_str)
    ext = p.suffix.lower().lstrip(".")
    mime = "jpeg" if ext in ("jpg", "jpeg") else ext
    data = base64.b64encode(p.read_bytes()).decode()
    return f"data:image/{mime};base64,{data};v={int(mtime)}_{size}".replace(
        f";v={int(mtime)}_{size}", ""
    ) if False else f"data:image/{mime};base64,{data}"


def header_slot(stem: str, label: str, fallback_svg: str) -> str:
    img_path = _find_image(stem)
    if img_path is not None:
        st_stat = img_path.stat()
        uri = _image_data_uri(str(img_path), st_stat.st_mtime, st_stat.st_size)
        cache_bust = f"{int(st_stat.st_mtime)}-{st_stat.st_size}"
        return (
            f"<div class='deity'>"
            f"<img src='{uri}' data-v='{cache_bust}' alt='{label}'/>"
            f"<span>{label}</span>"
            f"</div>"
        )
    return f"<div class='deity'>{fallback_svg}<span>{label}</span></div>"


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;0,700;1,600&family=Newsreader:opsz,wght@6..72,400;6..72,500&family=Tiro+Devanagari+Sanskrit&display=swap');

:root {
  --paper: #f6f0e2;
  --paper-card: #fcf9f2;
  --ink: #3e2212;
  --ink-muted: #75533b;
  --accent: #8c3b19;
  --gold: #c2984b;
}

.stApp {
  background-color: var(--paper);
  background-image:
    url("data:image/svg+xml;base64,__BG_TILE__"),
    radial-gradient(ellipse at 50% 0%, rgba(217, 179, 115, 0.22) 0%, transparent 62%);
  background-size: 180px 180px, 100% 100%;
  color: var(--ink);
  font-family: 'Newsreader', Georgia, serif;
}

#MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; height: 0; }
.block-container { max-width: 1120px; padding-top: 1.4rem; padding-bottom: 2.5rem; }

h1, h2, h3 {
  font-family: 'Cormorant Garamond', Georgia, serif;
  color: var(--ink);
  letter-spacing: 0.01em;
}

.hero {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
  background: linear-gradient(160deg, #fffdf8 0%, #f3e7cf 100%);
  border: 1px solid rgba(194, 152, 75, 0.65);
  border-top: 4px solid var(--accent);
  border-radius: 18px;
  padding: 22px 26px;
  box-shadow: 0 12px 32px rgba(62, 34, 18, 0.08);
}
.hero .center { text-align: center; flex: 1; }
.hero .om {
  font-family: 'Tiro Devanagari Sanskrit', serif;
  font-size: 34px;
  line-height: 1.1;
  color: var(--accent);
}
.hero h1 {
  margin: 2px 0 4px;
  font-size: 42px;
  line-height: 1.05;
  color: var(--ink);
}
.hero .tagline {
  margin: 0;
  color: var(--ink-muted);
  font-size: 16px;
  font-style: italic;
}
.hero .mantra {
  font-family: 'Newsreader', Georgia, serif;
  margin-top: 10px;
  color: #7c5220;
  font-size: 15px;
  border-top: 1px dashed rgba(140, 59, 25, 0.25);
  padding-top: 8px;
  display: inline-block;
}

.deity {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 116px;
  flex-shrink: 0;
}
.deity svg, .deity img {
  width: 100px;
  height: 112px;
  object-fit: cover;
  border-radius: 12px;
  border: 1px solid rgba(194, 152, 75, 0.55);
  background: #fbf6ea;
}
.deity span {
  margin-top: 5px;
  font-size: 12px;
  color: var(--ink-muted);
  text-transform: uppercase;
  letter-spacing: 0.08em;
}

.shelf-rule {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 18px 0 20px;
  color: var(--ink-muted);
  font-size: 13px;
  letter-spacing: 0.14em;
  text-transform: uppercase;
}
.shelf-rule::before, .shelf-rule::after {
  content: "";
  flex: 1;
  height: 1px;
  background: linear-gradient(90deg, transparent, rgba(194, 152, 75, 0.7), transparent);
}

.book-card {
  background: var(--paper-card);
  border: 1px solid rgba(194, 152, 75, 0.45);
  border-radius: 14px;
  padding: 12px 12px 10px;
  box-shadow: 0 6px 18px rgba(62, 34, 18, 0.06);
  margin-bottom: 8px;
}
.card-title {
  font-family: 'Cormorant Garamond', Georgia, serif;
  font-weight: 700;
  font-size: 20px;
  color: var(--ink);
  margin: 10px 0 2px;
  line-height: 1.18;
  min-height: 48px;
}
.card-meta {
  font-size: 13px;
  color: var(--ink-muted);
  margin-bottom: 8px;
}

div[data-testid="stImage"] img {
  border-radius: 8px;
  border: 1px solid rgba(62, 34, 18, 0.14);
  box-shadow: 0 8px 20px rgba(62, 34, 18, 0.12);
  background: #fff;
}

.stButton>button, .stDownloadButton>button {
  border-radius: 10px;
  border: 1px solid rgba(140, 59, 25, 0.45);
  color: var(--ink);
  background: #fffdf8;
  font-family: 'Newsreader', Georgia, serif;
  font-weight: 500;
  transition: all 0.15s ease;
}
.stButton>button:hover, .stDownloadButton>button:hover {
  background: var(--accent);
  color: #fffdf8;
  border-color: var(--accent);
}

.st-key-bar div[data-testid="stHorizontalBlock"],
.st-key-nav div[data-testid="stHorizontalBlock"],
.st-key-nav2 div[data-testid="stHorizontalBlock"] {
  flex-wrap: nowrap !important;
  gap: 8px;
  align-items: end;
}
.st-key-bar div[data-testid="stColumn"],
.st-key-nav div[data-testid="stColumn"],
.st-key-nav2 div[data-testid="stColumn"] {
  min-width: 0 !important;
  width: auto !important;
  flex: 1 1 0 !important;
}

.reader-title {
  text-align: center;
  margin: 8px 0 12px;
  font-size: 32px;
}

.footer {
  text-align: center;
  color: var(--ink-muted);
  margin-top: 36px;
  padding-top: 14px;
  border-top: 1px solid rgba(194, 152, 75, 0.35);
  font-family: 'Tiro Devanagari Sanskrit', serif;
  font-size: 16px;
}

@media (max-width: 640px) {
  .hero { padding: 14px 12px; gap: 8px; }
  .deity { width: 58px; }
  .deity svg, .deity img { width: 54px; height: 64px; }
  .deity span { display: none; }
  .hero h1 { font-size: 28px; }
  .hero .om { font-size: 26px; }
  .hero .tagline { font-size: 13px; }
  .hero .mantra { font-size: 12px; }
  .st-key-grid div[data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; gap: 12px; }
  .st-key-grid div[data-testid="stColumn"] {
    flex: 0 0 calc(50% - 6px) !important;
    min-width: 0 !important;
    width: calc(50% - 6px) !important;
  }
  .card-title { font-size: 17px; min-height: 40px; }
}
</style>
""".replace("__BG_TILE__", BG_TILE)

st.markdown(CSS, unsafe_allow_html=True)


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


def header() -> None:
    tagline_text = f"{TAGLINE} · {AUTHOR_NAME}" if AUTHOR_NAME.strip() else TAGLINE
    st.markdown(
        f"""
<div class='hero'>
  {header_slot(LEFT_IMAGE_STEM, 'Telugu', shiva_emblem())}
  <div class='center'>
    <div class='om'>ॐ</div>
    <h1>{APP_NAME}</h1>
    <p class='tagline'>{tagline_text}</p>
    <div class='mantra'>{MANTRA}</div>
  </div>
  {header_slot(RIGHT_IMAGE_STEM, 'Telugu II', vishnu_emblem())}
</div>
<div class='shelf-rule'><span>Telugubooks Archive</span></div>
""",
        unsafe_allow_html=True,
    )


def library(books: list[Path]) -> None:
    if not books:
        st.info("No PDFs found in `books/`. Upload a PDF to GitHub under `books/` to publish it here.")
        return

    top_left, top_right = st.columns([4, 1])
    query = top_left.text_input(
        "Search",
        placeholder="Search titles or filenames…",
        label_visibility="collapsed",
    )
    if top_right.button("↻ Refresh", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    items = []
    for p in books:
        st_stat = p.stat()
        try:
            info = book_info(str(p), st_stat.st_mtime)
            items.append((p, st_stat.st_mtime, info))
        except Exception as exc:
            st.warning(f"Could not read `{p.name}`: {exc}")

    if query:
        q = query.lower()
        items = [(p, m, i) for p, m, i in items if q in i["title"].lower() or q in p.name.lower()]

    st.markdown(f"### Collected Works · {len(items)} book{'s' if len(items) != 1 else ''}")

    per_row = 4
    grid = st.container(key="grid")
    for start in range(0, len(items), per_row):
        cols = grid.columns(per_row, gap="medium")
        for col, (p, mtime, info) in zip(cols, items[start : start + per_row]):
            with col:
                st.markdown("<div class='book-card'>", unsafe_allow_html=True)
                try:
                    cover = render_page(str(p), mtime, 1, 0.65)
                    st.image(cover, use_container_width=True)
                except Exception as exc:
                    st.caption(f"Cover unavailable: {exc}")
                st.markdown(
                    f"<div class='card-title'>{info['title']}</div>"
                    f"<div class='card-meta'>{info['pages']} pages</div>",
                    unsafe_allow_html=True,
                )
                st.button(
                    "Open to Read",
                    key=f"read_{p.name}",
                    on_click=open_book,
                    args=(p.name,),
                    use_container_width=True,
                )
                st.markdown("</div>", unsafe_allow_html=True)


def reader(path: Path) -> None:
    mtime = path.stat().st_mtime
    info = book_info(str(path), mtime)
    total = info["pages"]
    st.session_state.page = max(1, min(total, st.session_state.get("page", 1)))

    with st.container(key="bar"):
        top = st.columns(2)
        top[0].button("← Back to Library", on_click=close_book, use_container_width=True)
        top[1].download_button(
            "Download PDF",
            path.read_bytes(),
            file_name=path.name,
            mime="application/pdf",
            use_container_width=True,
        )

    st.markdown(f"<h2 class='reader-title'>{info['title']}</h2>", unsafe_allow_html=True)

    page = st.session_state.page
    with st.container(key="nav"):
        nav = st.columns([1, 1.3, 1])
        nav[0].button("◀ Prev", on_click=step, args=(-1, total), disabled=page <= 1, use_container_width=True)
        nav[1].number_input(f"Page (of {total})", min_value=1, max_value=total, key="page")
        nav[2].button("Next ▶", on_click=step, args=(1, total), disabled=page >= total, use_container_width=True)

    zoom = st.session_state.get("zoom", 2.0)
    st.image(render_page(str(path), mtime, st.session_state.page, zoom), use_container_width=True)

    with st.container(key="nav2"):
        bottom = st.columns([1, 1.3, 1])
        bottom[0].button("◀ Prev ", on_click=step, args=(-1, total), disabled=page <= 1, use_container_width=True)
        bottom[1].markdown(
            f"<p style='text-align:center;color:#75533b;margin:8px 0'>{st.session_state.page} / {total}</p>",
            unsafe_allow_html=True,
        )
        bottom[2].button("Next ▶ ", on_click=step, args=(1, total), disabled=page >= total, use_container_width=True)

    st.select_slider(
        "Reading magnification",
        options=[1.0, 1.5, 2.0, 2.5],
        key="zoom",
        format_func=lambda z: {1.0: "Small", 1.5: "Medium", 2.0: "Large", 2.5: "Extra large"}[z],
    )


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
