"""Paleta, fontes e utilitários de SVG.

Tema: grafite + esmeralda. Superfícies planas, linhas finas, sem texturas.
Sans para títulos e texto, mono para rótulos técnicos.
"""
from __future__ import annotations

from xml.sax.saxutils import escape as _escape

# ── Paleta ────────────────────────────────────────────────────
BG = "#0d1117"        # grafite
PANEL = "#161b22"
PANEL_HI = "#1c2128"
LINE = "#262c36"
LINE_SOFT = "#1f242c"
TEXT = "#e6edf3"
MUTED = "#8b949e"
DIM = "#6e7681"

EMERALD = "#34d399"
EMERALD_DIM = "#1f6f54"
SKY = "#38bdf8"

# Sequência para barras de linguagem (do mais forte ao mais neutro)
SERIES = [EMERALD, SKY, "#7ee2b8", "#7dd3fc", "#8b949e", "#6e7681", "#484f58"]

# ── Fontes (SVG em <img> só usa fontes do sistema) ────────────
SANS = "'Inter','Segoe UI','SF Pro Text','Helvetica Neue','Helvetica','Arial',sans-serif"
MONO = "'JetBrains Mono','SFMono-Regular','Cascadia Mono','Consolas','Liberation Mono',monospace"

BASE_STYLE = f"""
.sans{{font-family:{SANS};}}
.mono{{font-family:{MONO};}}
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


def text_w(text: str, size: float, kind: str = "sans", weight: int = 400) -> float:
    """Largura aproximada de um texto (sem medir fonte de verdade)."""
    factor = {"sans": 0.54, "mono": 0.61}[kind]
    if kind == "sans" and weight >= 600:
        factor = 0.57
    return len(str(text)) * size * factor


def document(w: int, h: int, body: str, *, defs: str = "", style: str = "",
             title: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">'
        f"<title>{esc(title)}</title>"
        f"<defs>{defs}</defs>"
        f"<style>{BASE_STYLE}{style}</style>"
        f"{body}</svg>\n"
    )


def panel(x: float, y: float, w: float, h: float, *, rx: float = 12,
          fill: str = PANEL, stroke: str = LINE) -> str:
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1"/>')


def text(x: float, y: float, content: str, *, size: float = 14, fill: str = TEXT,
         kind: str = "sans", weight: int | str = 400, anchor: str = "start",
         spacing: float = 0, extra: str = "") -> str:
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (
        f'<text x="{x}" y="{y}" class="{kind}" font-size="{size}" fill="{fill}" '
        f'font-weight="{weight}" text-anchor="{anchor}"{ls} {extra}>{esc(content)}</text>'
    )


def pill(x: float, y: float, label: str, color: str, *, anchor: str = "start",
         size: float = 11) -> tuple[str, float]:
    """Etiqueta arredondada com contorno. Devolve (svg, largura)."""
    w = text_w(label, size, "mono") + 26
    if anchor == "end":
        x -= w
    h = 22
    svg = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2}" fill="none" '
           f'stroke="{color}" stroke-opacity=".55"/>'
           f'<circle cx="{x + 11}" cy="{y + h / 2}" r="2.5" fill="{color}"/>'
           + text(x + 18, y + 15, label, size=size, fill=color, kind="mono"))
    return svg, w
