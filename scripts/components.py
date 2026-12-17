"""Tiles do bento grid. Cada função devolve um SVG completo (string).

Larguras dos tiles (em px no viewBox) e a largura com que entram no README:
    terço      293  → 32.9%
    dois terços 590 → 66.3%
    metade     440  → 49.7%
    inteiro    880  → 100%
Cada tile tem 5px de margem transparente; o espaço entre tiles vem daí.
Tiles da mesma linha recebem a mesma altura, para alinharem.
"""
from __future__ import annotations

import datetime as dt

from theme import (DIM, EMERALD, EMERALD_DIM, LINE, LINE_SOFT, MUTED, PANEL,
                   PANEL_HI, SERIES, SKY, TEXT, document, panel, pill, text, text_w,
                   wrap)

THIRD, TWO_THIRDS, HALF, FULL = 293, 590, 440, 880
M = 5            # margem transparente de cada tile
PAD = 22         # respiro interno
MONTHS_PT = ["jan", "fev", "mar", "abr", "mai", "jun",
             "jul", "ago", "set", "out", "nov", "dez"]

STATUS = {
    "obra": ("em obra", SKY),
    "ar": ("no ar", EMERALD),
    "entregue": ("entregue", MUTED),
}


def _num(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def _grow(attr: str, start: float, end: float, delay: float, dur: float = 1.0) -> str:
    """Animação SMIL de entrada (funciona dentro de <img> no GitHub)."""
    total = delay + dur
    k = delay / total
    return (f'<animate attributeName="{attr}" values="{start:.1f};{start:.1f};{end:.1f}" '
            f'keyTimes="0;{k:.3f};1" calcMode="spline" keySplines="0 0 1 1;.2 .7 .3 1" '
            f'dur="{total:.2f}s" fill="freeze"/>')


def _tile(w: int, h: int, body: str, *, title: str, style: str = "") -> str:
    return document(w, h, panel(M + .5, M + .5, w - 2 * M - 1, h - 2 * M - 1) + body,
                    style=style, title=title)


def _label(x: float, y: float, s: str, color: str = MUTED) -> str:
    return text(x, y, s, size=11, fill=color, kind="mono")


def _chips(x0: float, y0: float, items, max_w: float, *, color=TEXT, size=11,
           fill=PANEL_HI, stroke=LINE, h=22, gap=6) -> tuple[list[str], float]:
    """Etiquetas em fluxo com quebra de linha. Devolve (svg, y final)."""
    out, x, y = [], x0, y0
    for it in items:
        w = text_w(it, size, "mono") + 16
        if x > x0 and x + w > x0 + max_w:
            x, y = x0, y + h + gap
        out.append(f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{h}" rx="5" fill="{fill}" stroke="{stroke}"/>')
        out.append(text(x + w / 2, y + h / 2 + 4, it, size=size, fill=color, kind="mono", anchor="middle"))
        x += w + gap
    return out, y + h


# ── Linha 1 ───────────────────────────────────────────────────
def hero(cfg: dict, stats: dict, H: int = 224) -> str:
    h = cfg["header"]
    x = M + PAD
    role = h["role"].lower()
    rw = text_w(role, 14, "mono")
    body = [
        text(x, 44, h["handle"], size=11.5, fill=DIM, kind="mono"),
        text(TWO_THIRDS - M - PAD, 44, h["place"].lower(), size=11.5, fill=DIM, kind="mono", anchor="end"),
        text(x - 2, 104, h["name"], size=40, weight=600),
        text(x, 134, role, size=14, fill=EMERALD, kind="mono"),
        f'<rect class="cursor" x="{x + rw + 4:.1f}" y="123" width="7.5" height="14" fill="{EMERALD}"/>',
        text(x, 162, h["stack_line"], size=14, fill=MUTED),
        f'<line x1="{x}" y1="182" x2="{TWO_THIRDS - M - PAD}" y2="182" stroke="{LINE_SOFT}"/>',
        f'<circle cx="{x + 4}" cy="{H - M - 23}" r="3.5" fill="{EMERALD}"><animate attributeName="opacity" '
        'values="1;.35;1" dur="2.4s" repeatCount="indefinite"/></circle>',
        text(x + 14, H - M - 19, f'build ok · atualizado {stats["updated"].strftime("%d/%m/%Y")}',
             size=11, fill=MUTED, kind="mono"),
    ]
    style = ".cursor{animation:blink 1.1s steps(1) infinite;}@keyframes blink{50%{opacity:0;}}"
    return _tile(TWO_THIRDS, H, "".join(body), title=f'{h["name"]} · {h["role"]}', style=style)


def metrics(stats: dict, H: int = 224) -> str:
    x = M + PAD
    mid = H / 2
    body = [
        _label(x, 42, "contribuições · 12 meses"),
        text(x - 1, 84, _num(stats["total"]), size=36, weight=600),
        f'<line x1="{x}" y1="{mid + 4}" x2="{THIRD - M - PAD}" y2="{mid + 4}" stroke="{LINE_SOFT}"/>',
        _label(x, mid + 32, "dias ativos"),
        text(x - 1, mid + 72, str(stats["active_days"]), size=36, weight=600),
        text(THIRD - M - PAD, mid + 72, f'{stats["best_streak"]}d seguidos', size=11,
             fill=EMERALD, kind="mono", anchor="end"),
    ]
    return _tile(THIRD, H, "".join(body), title="Números do ano")


# ── Linha 2 ───────────────────────────────────────────────────
def about_height(cfg: dict) -> int:
    lines = wrap(cfg["about"]["text"], 50)
    chips_rows = 2
    return int(64 + len(lines) * 23 + 34 + chips_rows * 28 + 18 + 2 * M)


def sheet_height(cfg: dict) -> int:
    return int(64 + len(cfg["about"]["sheet"]) * 31 + 6 + 2 * M)


def about(cfg: dict, H: int) -> str:
    x = M + PAD
    body = [_label(x, 42, "sobre", EMERALD)]
    y = 70
    for ln in wrap(cfg["about"]["text"], 50):
        body.append(text(x, y, ln, size=14.5, fill=TEXT))
        y += 23
    y += 16
    body.append(_label(x, y, "certificações"))
    chips, _ = _chips(x, y + 12, cfg.get("certifications", []), HALF - 2 * (M + PAD),
                      color=SKY, fill=LINE, stroke=LINE)
    body.extend(chips)
    return _tile(HALF, H, "".join(body), title="Sobre")


def sheet(cfg: dict, H: int) -> str:
    x = M + PAD
    items = cfg["about"]["sheet"]
    body = [_label(x, 42, "em resumo", EMERALD)]
    y = 64
    step = max(31, (H - 2 * M - 64 - 14) / len(items))
    for i, item in enumerate(items):
        if i:
            body.append(f'<line x1="{x}" y1="{y}" x2="{HALF - M - PAD}" y2="{y}" stroke="{LINE_SOFT}"/>')
        body.append(text(x, y + 20, item["label"].lower(), size=11, fill=MUTED, kind="mono"))
        body.append(text(x + 96, y + 20, item["value"], size=13, fill=TEXT))
        y += step
    return _tile(HALF, H, "".join(body), title="Agora")


# ── Projetos ──────────────────────────────────────────────────
def _window_art(x: float, y: float, w: float, h: float) -> str:
    """Wireframe abstrato de um painel de sistema (só decoração)."""
    o = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{PANEL_HI}" stroke="{LINE}"/>',
         f'<line x1="{x}" y1="{y + 22}" x2="{x + w}" y2="{y + 22}" stroke="{LINE}"/>']
    for i in range(3):
        o.append(f'<circle cx="{x + 12 + i * 10}" cy="{y + 11}" r="3" fill="{LINE}"/>')
    o.append(f'<rect x="{x + 10}" y="{y + 32}" width="{w * .22:.1f}" height="{h - 42}" rx="4" fill="{LINE_SOFT}"/>')
    for i in range(4):
        o.append(f'<rect x="{x + 18}" y="{y + 42 + i * 16}" width="{w * .22 - 16:.1f}" height="6" rx="3" '
                 f'fill="{EMERALD if i == 0 else LINE}"/>')
    cx0 = x + 10 + w * .22 + 10
    cw = (x + w - 10 - cx0 - 16) / 3
    for i in range(3):
        o.append(f'<rect x="{cx0 + i * (cw + 8):.1f}" y="{y + 32}" width="{cw:.1f}" height="34" rx="4" fill="{LINE_SOFT}"/>')
        o.append(f'<rect x="{cx0 + i * (cw + 8) + 8:.1f}" y="{y + 52}" width="{cw * .5:.1f}" height="6" rx="3" '
                 f'fill="{[EMERALD, SKY, MUTED][i]}"/>')
    bars = [.35, .55, .4, .7, .6, .85, .75, 1.0]
    bw = (x + w - 10 - cx0) / len(bars)
    base = y + h - 12
    top = y + 78
    for i, b in enumerate(bars):
        bh = (base - top) * b
        o.append(f'<rect x="{cx0 + i * bw + 3:.1f}" y="{base - bh:.1f}" width="{bw - 6:.1f}" height="{bh:.1f}" rx="2" '
                 f'fill="{EMERALD if i == len(bars) - 1 else EMERALD_DIM}">{_grow("height", 0, bh, .4 + i * .06)}'
                 f'{_grow("y", base, base - bh, .4 + i * .06)}</rect>')
    return "".join(o)


def project_featured(p: dict, H: int = 258) -> str:
    x = M + PAD
    label, color = STATUS.get(p.get("status", "obra"), STATUS["obra"])
    sp, _ = pill(x, 30, label, color)
    body = [sp, _label(x, 82, p["kicker"].lower() + " · destaque", EMERALD),
            text(x - 1, 114, p["title"], size=28, weight=600)]
    y = 142
    lines = wrap(p["description"], 42)
    if len(lines) > 3:
        lines = lines[:3]
        lines[2] = lines[2].rstrip(" ,.;:") + "…"
    for ln in lines:
        body.append(text(x, y, ln, size=13.5, fill=MUTED))
        y += 20
    tags, _ = _chips(x, H - M - PAD - 22, p.get("tags", [])[:4], 300, color=SKY, fill=LINE, stroke=LINE)
    body.extend(tags)
    body.append(_window_art(340, 30, TWO_THIRDS - M - PAD - 340, H - 60))
    return _tile(TWO_THIRDS, H, "".join(body), title=p["title"])


def project_small(p: dict, H: int = 258) -> str:
    x = M + PAD
    label, color = STATUS.get(p.get("status", "obra"), STATUS["obra"])
    sp, _ = pill(x, 30, label, color)
    vis = "privado" if p.get("private") else "público"
    body = [sp, text(THIRD - M - PAD, 45, vis, size=10.5, fill=DIM, kind="mono", anchor="end"),
            text(x - 1, 90, p["title"], size=19, weight=600),
            _label(x, 112, p["kicker"].lower())]
    y = 140
    for ln in wrap(p["description"], 35)[:4]:
        body.append(text(x, y, ln, size=12.5, fill=MUTED))
        y += 18
    # só as tags que cabem numa linha
    max_w = THIRD - 2 * (M + PAD)
    used, keep = 0.0, []
    for t in p.get("tags", []):
        w = text_w(t, 11, "mono") + 16
        if used + w > max_w:
            break
        keep.append(t)
        used += w + 6
    tags, _ = _chips(x, H - M - PAD - 22, keep, max_w, color=SKY, fill=LINE, stroke=LINE)
    body.extend(tags)
    return _tile(THIRD, H, "".join(body), title=p["title"])


# ── Atividade ─────────────────────────────────────────────────
def chart(stats: dict, H: int = 264) -> str:
    x0, x1 = M + PAD, TWO_THIRDS - M - PAD
    months = stats["months"]
    counts = [c for _, c in months]
    mx = max(counts) or 1
    peak = counts.index(mx)
    base, bar_h = H - M - 44, H - 120
    body = [_label(x0, 42, "contribuições por mês", EMERALD),
            text(x1, 42, f'{_num(stats["commits"])} commits', size=11, fill=MUTED, kind="mono", anchor="end")]
    step = (x1 - x0) / len(counts)
    bw = step * .6
    for i, (key, c) in enumerate(months):
        bx = x0 + i * step + (step - bw) / 2
        hh = max(bar_h * c / mx, 2)
        hl = i in (peak, len(counts) - 1)
        body.append(f'<rect x="{bx:.1f}" y="{base - hh:.1f}" width="{bw:.1f}" height="{hh:.1f}" rx="3" '
                    f'fill="{EMERALD if hl else EMERALD_DIM}">{_grow("height", 0, hh, i * .05)}'
                    f'{_grow("y", base, base - hh, i * .05)}</rect>')
        if hl:
            body.append(text(bx + bw / 2, base - hh - 7, _num(c), size=10.5, fill=TEXT, kind="mono", anchor="middle"))
        body.append(text(bx + bw / 2, base + 18, MONTHS_PT[int(key[5:]) - 1], size=10.5, fill=DIM,
                         kind="mono", anchor="middle"))
    body.append(f'<line x1="{x0}" y1="{base + .5}" x2="{x1}" y2="{base + .5}" stroke="{LINE}"/>')
    return _tile(TWO_THIRDS, H, "".join(body), title="Contribuições por mês")


def languages(stats: dict, H: int = 264) -> str:
    x0, x1 = M + PAD, THIRD - M - PAD
    body = [_label(x0, 42, "linguagens", EMERALD)]
    langs = stats["languages"]
    avail = H - 2 * M - 62 - 14
    step = min(26, avail / max(len(langs), 1))
    y = 68
    for i, (name, pct) in enumerate(langs):
        body.append(text(x0, y, name, size=12.5, fill=TEXT))
        body.append(text(x1, y, f"{pct * 100:.1f}%", size=10.5, fill=MUTED, kind="mono", anchor="end"))
        w = max((x1 - x0) * pct, 3)
        body.append(f'<rect x="{x0}" y="{y + 6}" width="{x1 - x0}" height="3.5" rx="1.75" fill="{LINE_SOFT}"/>')
        body.append(f'<rect x="{x0}" y="{y + 6}" width="{w:.1f}" height="3.5" rx="1.75" '
                    f'fill="{SERIES[i % len(SERIES)]}">{_grow("width", 0, w, i * .08)}</rect>')
        y += step
    return _tile(THIRD, H, "".join(body), title="Linguagens")


# ── Stack ─────────────────────────────────────────────────────
def stack(cfg: dict) -> str:
    cats = cfg["toolbox"]
    cols = 3
    inner = FULL - 2 * (M + PAD)
    col_w = inner / cols
    rows = [cats[i:i + cols] for i in range(0, len(cats), cols)]
    body = [_label(M + PAD, 42, "stack", EMERALD)]
    y = 62
    for r, row in enumerate(rows):
        heights = []
        cells = []
        for c, cat in enumerate(row):
            x = M + PAD + c * col_w
            cells.append(text(x, y + 16, cat["name"].lower(), size=11, fill=MUTED, kind="mono"))
            lines, cur = [], ""
            for it in cat["items"]:
                cand = f"{cur} · {it}" if cur else it
                if len(cand) > 36 and cur:
                    lines.append(cur)
                    cur = it
                else:
                    cur = cand
            lines.append(cur)
            for k, ln in enumerate(lines):
                cells.append(text(x, y + 40 + k * 20, ln, size=13, fill=TEXT))
            heights.append(40 + len(lines) * 20)
        if r:
            body.append(f'<line x1="{M + PAD}" y1="{y - 6}" x2="{FULL - M - PAD}" y2="{y - 6}" stroke="{LINE_SOFT}"/>')
        body.extend(cells)
        y += max(heights) + 14
    H = int(y + 8 + M)
    return _tile(FULL, H, "".join(body), title="Stack")


# ── Rodapé ────────────────────────────────────────────────────
def footer(cfg: dict, stats: dict) -> str:
    H = 46
    src = "dados de exemplo" if stats["source"] == "demo" else "dados públicos do GitHub"
    body = text(FULL / 2, 28, f'{cfg["footer_sign"]} · {src} · {stats["updated"].strftime("%d/%m/%Y %H:%M")}',
                size=11, fill=DIM, kind="mono", anchor="middle")
    return document(FULL, H, body, title="Rodapé")
