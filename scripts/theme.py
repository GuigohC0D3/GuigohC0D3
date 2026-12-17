"""Paleta, fontes e utilitários de SVG.

Identidade: madeira escura + cobre + pátina (o verde do cobre oxidado).
Serifa para títulos (lado rústico), mono para rótulos (lado técnico).
"""
from __future__ import annotations

from xml.sax.saxutils import escape as _escape

# ── Paleta ────────────────────────────────────────────────────
BG = "#14100d"        # nogueira quase preta
PANEL = "#1c1713"
PANEL_HI = "#241d18"
LINE = "#3a2e25"
LINE_SOFT = "#2b231d"
TEXT = "#efe4d4"      # osso
MUTED = "#b0a08c"
DIM = "#76675a"

COPPER = "#c8743f"
AMBER = "#e3a857"
PATINA = "#5fa39a"
MOSS = "#9aa65c"
RUST = "#c0573d"

ACCENTS = {
    "copper": COPPER,
    "amber": AMBER,
    "patina": PATINA,
    "moss": MOSS,
    "rust": RUST,
}

# Tons de madeira para os anéis de crescimento
WOOD = ["#5a3620", "#6e4327", "#83512e", "#96603a", "#a87146", "#b98256"]

# ── Fontes (SVG em <img> só usa fontes do sistema) ────────────
SERIF = "'Roboto Slab','Rockwell','Zilla Slab','Georgia','Times New Roman',serif"
MONO = "'JetBrains Mono','SFMono-Regular','Cascadia Mono','Consolas','Liberation Mono',monospace"
SANS = "'Inter','Segoe UI','Helvetica Neue','Helvetica','Arial',sans-serif"

BASE_STYLE = f"""
.serif{{font-family:{SERIF};}}
.mono{{font-family:{MONO};}}
.sans{{font-family:{SANS};}}
"""

# Grão de papel/madeira, recortado no formato do elemento que o usa.
GRAIN_DEF = """
<filter id="grain" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="7" stitchTiles="stitch" result="n"/>
  <feColorMatrix in="n" type="matrix" values="0 0 0 0 1  0 0 0 0 0.86  0 0 0 0 0.7  0.32 0 0 0 -0.13" result="c"/>
  <feComposite in="c" in2="SourceGraphic" operator="in"/>
</filter>
"""

# Veio de madeira esticado na horizontal.
WOOD_DEF = """
<filter id="wood" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.0025 0.16" numOctaves="2" seed="11" result="n"/>
  <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.85  0 0 0 0 0.5  0 0 0 0 0.28  0.55 0 0 0 -0.27" result="c"/>
  <feComposite in="c" in2="SourceGraphic" operator="in"/>
</filter>
"""

# Tinta de carimbo: borda tremida e falhas de tinta.
STAMP_DEF = """
<filter id="stamp" x="-10%" y="-10%" width="120%" height="120%">
  <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="4" result="t"/>
  <feDisplacementMap in="SourceGraphic" in2="t" scale="1.8" xChannelSelector="R" yChannelSelector="G" result="d"/>
  <feTurbulence type="fractalNoise" baseFrequency="1.6" numOctaves="1" seed="9" result="s"/>
  <feColorMatrix in="s" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  -3 0 0 0 2.25" result="m"/>
  <feComposite in="d" in2="m" operator="in"/>
</filter>
"""


def esc(value) -> str:
    return _escape(str(value), {'"': "&quot;"})


def wrap(text: str, max_chars: int) -> list[str]:
    """Quebra de linha por palavras com limite aproximado de caracteres."""
    words = " ".join(str(text).split()).split(" ")
    lines: list[str] = []
    cur = ""
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= max_chars:
            cur += " " + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_w(text: str, size: float, kind: str = "sans") -> float:
    """Largura aproximada de um texto (sem medir fonte de verdade)."""
    factor = {"sans": 0.54, "mono": 0.61, "serif": 0.56}[kind]
    return len(str(text)) * size * factor


def document(w: int, h: int, body: str, *, defs: str = "", style: str = "",
             title: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">'
        f"<title>{esc(title)}</title>"
        f"<defs>{GRAIN_DEF}{defs}</defs>"
        f"<style>{BASE_STYLE}{style}</style>"
        f"{body}</svg>\n"
    )


def rivet(x: float, y: float) -> str:
    """Rebite de canto: o detalhe de oficina dos painéis."""
    return (
        f'<circle cx="{x}" cy="{y}" r="3.2" fill="#2c231d" stroke="#4a3b30" stroke-width="1"/>'
        f'<circle cx="{x - 0.9}" cy="{y - 0.9}" r="0.9" fill="#6b5646"/>'
    )


def panel(x: float, y: float, w: float, h: float, *, rx: float = 12,
          fill: str = PANEL, stroke: str = LINE, rivets: bool = True,
          grain: bool = True) -> str:
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
           f'fill="{fill}" stroke="{stroke}" stroke-width="1"/>']
    if grain:
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
                   f'fill="#000" filter="url(#grain)"/>')
    if rivets:
        m = 10
        for cx, cy in ((x + m, y + m), (x + w - m, y + m),
                       (x + m, y + h - m), (x + w - m, y + h - m)):
            out.append(rivet(cx, cy))
    return "".join(out)


def text(x: float, y: float, content: str, *, size: float = 14, fill: str = TEXT,
         kind: str = "sans", weight: int | str = 400, anchor: str = "start",
         spacing: float = 0, extra: str = "") -> str:
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (
        f'<text x="{x}" y="{y}" class="{kind}" font-size="{size}" fill="{fill}" '
        f'font-weight="{weight}" text-anchor="{anchor}"{ls} {extra}>{esc(content)}</text>'
    )
