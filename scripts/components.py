"""Cada função devolve um SVG completo (string)."""
from __future__ import annotations

import datetime as dt

from theme import (BG, DIM, EMERALD, EMERALD_DIM, LINE, LINE_SOFT, MUTED, PANEL,
                   PANEL_HI, SERIES, SKY, TEXT, document, panel, pill, text, text_w,
                   wrap)

W = 880
MONTHS_PT = ["jan", "fev", "mar", "abr", "mai", "jun",
             "jul", "ago", "set", "out", "nov", "dez"]


def _fmt_date(d: dt.datetime) -> str:
    return d.strftime("%d/%m/%Y")


def _num(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def _grow(attr: str, start: float, end: float, delay: float, dur: float = 1.0) -> str:
    """Animação SMIL de entrada (funciona dentro de <img> no GitHub)."""
    total = delay + dur
    k = delay / total
    return (f'<animate attributeName="{attr}" values="{start:.1f};{start:.1f};{end:.1f}" '
            f'keyTimes="0;{k:.3f};1" calcMode="spline" keySplines="0 0 1 1;.2 .7 .3 1" '
            f'dur="{total:.2f}s" fill="freeze"/>')


# ══════════════════════════════════════════════════════════════
#  Cabeçalho
# ══════════════════════════════════════════════════════════════
def header(cfg: dict, stats: dict) -> str:
    h = cfg["header"]
    stages = cfg["stages"]
    H = 262
    role = h["role"].lower()
    role_w = text_w(role, 15, "mono")
    body = [
        panel(0.5, 0.5, W - 1, H - 1),
        text(36, 46, h["handle"], size=12, fill=DIM, kind="mono"),
        text(W - 36, 46, f'{h["place"].lower()} · atualizado {_fmt_date(stats["updated"])}',
             size=11.5, fill=DIM, kind="mono", anchor="end"),
        text(34, 112, h["name"], size=46, weight=600),
        text(36, 146, role, size=15, fill=EMERALD, kind="mono"),
        f'<rect class="cursor" x="{36 + role_w + 4:.1f}" y="134" width="8" height="15" fill="{EMERALD}"/>',
        text(36, 174, h["stack_line"], size=15, fill=MUTED),
    ]

    # pipeline: uma etapa por seção do README
    y = 206
    x0, x1 = 44, W - 220
    n = len(stages)
    xs = [x0 + i * (x1 - x0) / (n - 1) for i in range(n)]
    length = x1 - x0
    body.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{LINE}" stroke-width="1.5"/>')
    body.append(f'<line class="prog" x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{EMERALD}" '
                f'stroke-width="1.5" stroke-dasharray="{length}" stroke-dashoffset="{length}"/>')
    css = []
    for i, (x, st) in enumerate(zip(xs, stages)):
        p = 70 * i / (n - 1)
        css.append(f"@keyframes n{i}{{0%,{max(p - .01, 0):.2f}%{{opacity:0}}"
                   f"{p + .5:.2f}%,92%{{opacity:1}}97%,100%{{opacity:0}}}}"
                   f".n{i}{{opacity:0;animation:n{i} 8s linear infinite;}}")
        body.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{PANEL}" stroke="{LINE}" stroke-width="1.5"/>')
        body.append(f'<circle class="n{i}" cx="{x}" cy="{y}" r="5" fill="{EMERALD}"/>')
        body.append(text(x, y + 26, st["title"].lower(), size=11.5, fill=MUTED, kind="mono", anchor="middle"))
    body.append(text(W - 36, y + 4, "✓ build ok", size=11.5, fill=EMERALD, kind="mono", anchor="end"))

    style = (
        ".cursor{animation:blink 1.1s steps(1) infinite;}"
        "@keyframes blink{50%{opacity:0;}}"
        f"@keyframes prog{{0%{{stroke-dashoffset:{length};opacity:1}}70%,92%{{stroke-dashoffset:0;opacity:1}}"
        f"97%{{stroke-dashoffset:0;opacity:0}}100%{{stroke-dashoffset:{length};opacity:0}}}}"
        ".prog{animation:prog 8s linear infinite;}"
        + "".join(css)
    )
    return document(W, H, "".join(body), style=style, title=f'{h["name"]} · {h["role"]}')


# ══════════════════════════════════════════════════════════════
#  Título de seção
# ══════════════════════════════════════════════════════════════
def section(index: int, stage: dict, total: int) -> str:
    H = 54
    body = [
        text(2, 33, f"{index:02d}", size=13, fill=EMERALD, kind="mono"),
        text(34, 34, stage["title"], size=21, weight=600),
        text(W - 2, 33, f"{index}/{total}", size=11.5, fill=DIM, kind="mono", anchor="end"),
        f'<line x1="0" y1="{H - 1}" x2="{W}" y2="{H - 1}" stroke="{LINE}"/>',
    ]
    return document(W, H, "".join(body), title=stage["title"])


# ══════════════════════════════════════════════════════════════
#  Sobre: texto, ficha e trajetória
# ══════════════════════════════════════════════════════════════
def about(cfg: dict) -> str:
    a = cfg["about"]
    pad = 32
    y = 54
    body = []
    for ln in wrap(a["text"], 94):
        body.append(text(pad, y, ln, size=15.5, fill=TEXT))
        y += 26

    # ficha em duas colunas
    y += 16
    col_w = (W - 2 * pad) / 2
    rows = [a["sheet"][i:i + 2] for i in range(0, len(a["sheet"]), 2)]
    for r, row in enumerate(rows):
        body.append(f'<line x1="{pad}" y1="{y}" x2="{W - pad}" y2="{y}" stroke="{LINE_SOFT}"/>')
        for c, item in enumerate(row):
            x = pad + c * col_w
            body.append(text(x, y + 24, item["label"].lower(), size=11.5, fill=MUTED, kind="mono"))
            body.append(text(x + 104, y + 24, item["value"], size=14, fill=TEXT))
        y += 38
    body.append(f'<line x1="{pad}" y1="{y}" x2="{W - pad}" y2="{y}" stroke="{LINE_SOFT}"/>')

    # trajetória
    y += 34
    body.append(text(pad, y, "trajetória", size=11.5, fill=MUTED, kind="mono"))
    events = cfg["timeline"]
    axis = y + 66
    x0, x1 = pad + 64, W - pad - 64
    n = len(events)
    xs = [x0 + i * (x1 - x0) / max(n - 1, 1) for i in range(n)]
    body.append(f'<line x1="{pad}" y1="{axis}" x2="{xs[-2]}" y2="{axis}" stroke="{LINE}" stroke-width="1.5"/>')
    body.append(f'<line x1="{xs[-2]}" y1="{axis}" x2="{W - pad}" y2="{axis}" stroke="{EMERALD}" '
                f'stroke-width="1.5" stroke-dasharray="3 4"/>')
    for i, (x, ev) in enumerate(zip(xs, events)):
        hl = ev.get("highlight")
        if i % 2 == 0:
            dy, ty = axis - 34, axis - 15
        else:
            dy, ty = axis + 28, axis + 46
        if hl:
            body.append(f'<circle cx="{x}" cy="{axis}" r="5" fill="none" stroke="{EMERALD}">'
                        '<animate attributeName="r" values="5;14" dur="2.2s" repeatCount="indefinite"/>'
                        '<animate attributeName="opacity" values=".8;0" dur="2.2s" repeatCount="indefinite"/></circle>')
        body.append(f'<circle cx="{x}" cy="{axis}" r="4.5" fill="{EMERALD if hl else PANEL}" '
                    f'stroke="{EMERALD if hl else MUTED}" stroke-width="1.5"/>')
        body.append(text(x, dy, ev["date"].lower(), size=11, fill=EMERALD if hl else DIM,
                         kind="mono", anchor="middle"))
        body.append(text(x, ty, ev["title"], size=13, fill=TEXT, anchor="middle"))
    H = int(axis + 78)
    return document(W, H, panel(0.5, 0.5, W - 1, H - 1) + "".join(body), title="Sobre")


# ══════════════════════════════════════════════════════════════
#  Card de projeto
# ══════════════════════════════════════════════════════════════
STATUS = {
    "obra": ("em obra", SKY),
    "ar": ("no ar", EMERALD),
    "entregue": ("entregue", MUTED),
}


def project_card(p: dict) -> str:
    CW, H = 430, 188
    label, scolor = STATUS.get(p.get("status", "obra"), STATUS["obra"])
    body = [panel(0.5, 0.5, CW - 1, H - 1, rx=10)]
    body.append(text(22, 34, p["kicker"].lower(), size=11, fill=MUTED, kind="mono"))
    sp, _ = pill(CW - 20, 18, label, scolor, anchor="end")
    body.append(sp)
    body.append(text(22, 66, p["title"], size=20, weight=600))
    y = 92
    for ln in wrap(p["description"], 56)[:3]:
        body.append(text(22, y, ln, size=13, fill=MUTED))
        y += 19
    tx = 22
    for tag in p.get("tags", []):
        tw = text_w(tag, 11, "mono") + 16
        body.append(f'<rect x="{tx}" y="150" width="{tw}" height="20" rx="4" fill="{LINE}"/>')
        body.append(text(tx + tw / 2, 164, tag, size=11, fill=SKY, kind="mono", anchor="middle"))
        tx += tw + 6
    vis = "privado" if p.get("private") else "público"
    body.append(text(CW - 22, 164, vis, size=10.5, fill=DIM, kind="mono", anchor="end"))
    return document(CW, H + 12, "".join(body), title=p["title"])  # +12: respiro entre linhas


# ══════════════════════════════════════════════════════════════
#  Stack: uma linha por categoria
# ══════════════════════════════════════════════════════════════
def toolbox(cfg: dict) -> str:
    cats = cfg["toolbox"]
    pad, label_w = 24, 168
    cx0, cx1 = pad + label_w, W - pad
    gap, ch, row_gap = 6, 24, 8
    body = []
    y = 0.5
    rows_svg = []
    for i, cat in enumerate(cats):
        lines, line, lw = [], [], 0.0
        for it in cat["items"]:
            w = text_w(it, 12, "mono") + 20
            if line and lw + w > cx1 - cx0:
                lines.append(line)
                line, lw = [], 0.0
            line.append((it, w))
            lw += w + gap
        lines.append(line)
        block_h = len(lines) * ch + (len(lines) - 1) * row_gap + 32
        if i:
            rows_svg.append(f'<line x1="{pad}" y1="{y}" x2="{W - pad}" y2="{y}" stroke="{LINE_SOFT}"/>')
        rows_svg.append(text(pad, y + 16 + 16, cat["name"].lower(), size=12, fill=MUTED, kind="mono"))
        cy = y + 16
        for ln in lines:
            cx = cx0
            for it, w in ln:
                rows_svg.append(f'<rect x="{cx}" y="{cy}" width="{w}" height="{ch}" rx="6" '
                                f'fill="{PANEL_HI}" stroke="{LINE}"/>')
                rows_svg.append(text(cx + w / 2, cy + 16, it, size=12, fill=TEXT, kind="mono", anchor="middle"))
                cx += w + gap
            cy += ch + row_gap
        y += block_h
    H = int(y + 1)
    body.append(panel(0.5, 0.5, W - 1, H - 1))
    body.extend(rows_svg)
    return document(W, H, "".join(body), title="Stack")


# ══════════════════════════════════════════════════════════════
#  Atividade: números, contribuições por mês e linguagens
# ══════════════════════════════════════════════════════════════
def activity(stats: dict) -> str:
    H = 372
    body = [panel(0.5, 0.5, W - 1, H - 1)]
    metrics = [
        (_num(stats["total"]), "contribuições · 12 meses"),
        (_num(stats["commits"]), "commits"),
        (str(stats["active_days"]), "dias ativos"),
        (f'{stats["best_streak"]}', "maior sequência (dias)"),
    ]
    mw = (W - 48) / 4
    for i, (val, lab) in enumerate(metrics):
        x = 24 + i * mw + (12 if i else 0)
        if i:
            body.append(f'<line x1="{24 + i * mw}" y1="30" x2="{24 + i * mw}" y2="92" stroke="{LINE_SOFT}"/>')
        body.append(text(x, 66, val, size=30, weight=600))
        body.append(text(x, 88, lab, size=11, fill=MUTED, kind="mono"))
    body.append(f'<line x1="24" y1="116" x2="{W - 24}" y2="116" stroke="{LINE}"/>')

    # contribuições por mês
    months = stats["months"]
    counts = [c for _, c in months]
    mx = max(counts) or 1
    peak = counts.index(mx)
    gx0, gx1 = 24, 500
    base, bar_h = 300, 128
    body.append(text(gx0, 146, "contribuições por mês", size=11.5, fill=MUTED, kind="mono"))
    step = (gx1 - gx0) / len(counts)
    bw = step * 0.62
    for i, (key, c) in enumerate(months):
        bx = gx0 + i * step + (step - bw) / 2
        hh = max(bar_h * c / mx, 2)
        hl = i == peak or i == len(counts) - 1
        body.append(f'<rect x="{bx:.1f}" y="{base - hh:.1f}" width="{bw:.1f}" height="{hh:.1f}" rx="3" '
                    f'fill="{EMERALD if hl else EMERALD_DIM}">{_grow("height", 0, hh, i * .05)}'
                    f'{_grow("y", base, base - hh, i * .05)}</rect>')
        if hl:
            body.append(text(bx + bw / 2, base - hh - 7, _num(c), size=10.5, fill=TEXT, kind="mono",
                             anchor="middle"))
        body.append(text(bx + bw / 2, base + 18, MONTHS_PT[int(key[5:]) - 1], size=10.5,
                         fill=DIM, kind="mono", anchor="middle"))
    body.append(f'<line x1="{gx0}" y1="{base + .5}" x2="{gx1}" y2="{base + .5}" stroke="{LINE}"/>')

    # linguagens
    lx0, lx1 = 548, W - 24
    body.append(f'<line x1="524" y1="140" x2="524" y2="{base + 18}" stroke="{LINE_SOFT}"/>')
    body.append(text(lx0, 146, "linguagens", size=11.5, fill=MUTED, kind="mono"))
    y = 174
    for i, (name, pct) in enumerate(stats["languages"]):
        body.append(text(lx0, y, name, size=13, fill=TEXT))
        body.append(text(lx1, y, f"{pct * 100:.1f}%", size=11, fill=MUTED, kind="mono", anchor="end"))
        bw_ = max((lx1 - lx0) * pct, 3)
        body.append(f'<rect x="{lx0}" y="{y + 7}" width="{lx1 - lx0}" height="4" rx="2" fill="{LINE_SOFT}"/>')
        body.append(f'<rect x="{lx0}" y="{y + 7}" width="{bw_:.1f}" height="4" rx="2" '
                    f'fill="{SERIES[i % len(SERIES)]}">{_grow("width", 0, bw_, i * .08)}</rect>')
        y += 27

    src = ("dados de exemplo" if stats["source"] == "demo" else "fonte: API pública do GitHub")
    body.append(text(24, H - 20, f'{src} · {stats["updated"].strftime("%d/%m/%Y %H:%M")}',
                     size=10.5, fill=DIM, kind="mono"))
    return document(W, H, "".join(body), title="Atividade")


# ══════════════════════════════════════════════════════════════
#  Rodapé
# ══════════════════════════════════════════════════════════════
def footer(cfg: dict, stats: dict) -> str:
    H = 64
    body = [
        f'<line x1="0" y1="12" x2="{W}" y2="12" stroke="{LINE}"/>',
        text(W / 2, 44, f'{cfg["footer_sign"]} · {_fmt_date(stats["updated"])}', size=11.5,
             fill=DIM, kind="mono", anchor="middle"),
    ]
    return document(W, H, "".join(body), title="Rodapé")
