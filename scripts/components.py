"""Cada função devolve um SVG completo (string)."""
from __future__ import annotations

import datetime as dt
import math

from theme import (ACCENTS, AMBER, BG, COPPER, DIM, LINE, LINE_SOFT, MOSS, MUTED,
                   PANEL, PANEL_HI, PATINA, RUST, STAMP_DEF, TEXT, WOOD, WOOD_DEF,
                   document, esc, panel, rivet, text, text_w, wrap)

W = 880
MONTHS_PT = ["jan", "fev", "mar", "abr", "mai", "jun",
             "jul", "ago", "set", "out", "nov", "dez"]
WEEKDAYS_PT = ["seg", "ter", "qua", "qui", "sex", "sáb", "dom"]
WEEKDAYS_FULL = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]


def _fmt_date(d: dt.datetime) -> str:
    return d.strftime("%d/%m/%Y")


def _num(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def _month_label(key: str) -> str:
    y, m = key.split("-")
    return f"{MONTHS_PT[int(m) - 1]}/{y[2:]}"


def _grow(attr: str, start: float, end: float, delay: float, dur: float = 1.1) -> str:
    """Animação SMIL de entrada (funciona dentro de <img> no GitHub)."""
    total = delay + dur
    k = delay / total
    return (f'<animate attributeName="{attr}" values="{start:.1f};{start:.1f};{end:.1f}" '
            f'keyTimes="0;{k:.3f};1" calcMode="spline" keySplines="0 0 1 1;.2 .7 .3 1" '
            f'dur="{total:.2f}s" fill="freeze"/>')


def _check(cx: float, cy: float, color: str, s: float = 1.0) -> str:
    return (f'<path d="M{cx - 4 * s} {cy} l{3 * s} {3 * s} l{5.5 * s} {-6 * s}" fill="none" '
            f'stroke="{color}" stroke-width="{2 * s}" stroke-linecap="round" stroke-linejoin="round"/>')


# ══════════════════════════════════════════════════════════════
#  Cabeçalho: nome, carimbo e o pipeline que vira o índice
# ══════════════════════════════════════════════════════════════
def header(cfg: dict, stats: dict) -> str:
    h = cfg["header"]
    stages = cfg["stages"]
    H = 310
    name_w = text_w(h["name"], 56, "serif")

    body = [
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="16" fill="{BG}" stroke="{LINE}"/>',
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="16" fill="#000" filter="url(#wood)"/>',
        f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="16" fill="#000" filter="url(#grain)"/>',
        # linha de topo
        text(36, 44, f'{h["place"].upper()}   ·   {h["coords"]}', size=11, fill=DIM,
             kind="mono", spacing=2),
        text(W - 36, 44, f'build diário · {_fmt_date(stats["updated"])}', size=11,
             fill=DIM, kind="mono", anchor="end", spacing=1),
        f'<line x1="36" y1="60" x2="76" y2="60" stroke="{COPPER}" stroke-width="2"/>',
        # nome + traço de pincel
        text(34, 128, h["name"], size=56, kind="serif", weight=700),
        f'<path class="brush" d="M38 146 C {38 + name_w * .25} 140, {38 + name_w * .45} 151, '
        f'{38 + name_w * .62} 143" fill="none" stroke="{COPPER}" stroke-width="4" '
        f'stroke-linecap="round"/>',
        text(36, 184, h["role"].upper(), size=14, fill=AMBER, kind="mono", weight=600, spacing=4),
        text(36, 210, h["stack_line"], size=15, fill=MUTED),
    ]

    # carimbo circular
    cx, cy, r = 765, 128, 70
    ring_r = 61
    circ = 2 * math.pi * ring_r
    stamp_txt = h["stamp_text"]
    while text_w(stamp_txt, 10.5, "mono") + len(stamp_txt) * 2 < circ * 0.92:
        stamp_txt += h["stamp_text"]
    body.append(
        f'<g filter="url(#stamp)" opacity="0.92" transform="rotate(-12 {cx} {cy})">'
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{COPPER}" stroke-width="2.4"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r - 17}" fill="none" stroke="{COPPER}" stroke-width="1.2"/>'
        f'<path id="ringpath" d="M {cx - ring_r} {cy} a {ring_r} {ring_r} 0 1 1 {2 * ring_r} 0 '
        f'a {ring_r} {ring_r} 0 1 1 {-2 * ring_r} 0" fill="none"/>'
        f'<g><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="60s" repeatCount="indefinite"/><text class="mono" font-size="10.5" fill="{COPPER}" font-weight="700">'
        f'<textPath href="#ringpath" textLength="{circ * 0.985:.1f}" lengthAdjust="spacing">'
        f'{esc(stamp_txt.strip())}</textPath></text></g>'
        + text(cx, cy + 12, h["monogram"], size=36, fill=COPPER, kind="serif", weight=700,
               anchor="middle")
        + f'<line x1="{cx - 22}" y1="{cy + 22}" x2="{cx + 22}" y2="{cy + 22}" stroke="{COPPER}" stroke-width="1.2"/>'
        + "</g>"
    )

    # pipeline = índice das seções
    body.append(f'<line x1="36" y1="234" x2="{W - 36}" y2="234" stroke="{LINE}" stroke-dasharray="2 5"/>')
    y = 266
    x0, x1 = 70, W - 70
    n = len(stages)
    xs = [x0 + i * (x1 - x0) / (n - 1) for i in range(n)]
    length = x1 - x0
    body.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{LINE}" stroke-width="2"/>')
    body.append(f'<line class="prog" x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="{COPPER}" '
                f'stroke-width="2" stroke-dasharray="{length}" stroke-dashoffset="{length}"/>')
    css_nodes = []
    for i, (x, st) in enumerate(zip(xs, stages)):
        p = 75 * i / (n - 1)
        css_nodes.append(
            f"@keyframes n{i}{{0%,{max(p - .01, 0):.2f}%{{opacity:0}}"
            f"{p + .5:.2f}%,92%{{opacity:1}}97%,100%{{opacity:0}}}}"
            f".n{i}{{opacity:0;animation:n{i} 9s linear infinite;}}"
        )
        body.append(f'<circle cx="{x}" cy="{y}" r="10" fill="{PANEL}" stroke="{LINE}" stroke-width="2"/>')
        body.append(f'<g class="n{i}"><circle cx="{x}" cy="{y}" r="10" fill="{COPPER}"/>'
                    f'{_check(x - .5, y + .5, BG, .95)}</g>')
        body.append(text(x, y - 20, f"{i + 1:02d}", size=9.5, fill=DIM, kind="mono", anchor="middle"))
        body.append(text(x, y + 30, st["id"], size=11.5, fill=MUTED, kind="mono", anchor="middle"))

    style = (
        ".brush{stroke-dasharray:520;stroke-dashoffset:520;animation:draw 1.4s .4s ease-out forwards;}"
        "@keyframes draw{to{stroke-dashoffset:0;}}"
        f"@keyframes prog{{0%{{stroke-dashoffset:{length};opacity:1}}75%,92%{{stroke-dashoffset:0;opacity:1}}"
        f"97%{{stroke-dashoffset:0;opacity:0}}100%{{stroke-dashoffset:{length};opacity:0}}}}"
        ".prog{animation:prog 9s linear infinite;}"
        + "".join(css_nodes)
    )
    return document(W, H, "".join(body), defs=WOOD_DEF + STAMP_DEF, style=style,
                    title=f'{h["name"]} · {h["role"]}')


# ══════════════════════════════════════════════════════════════
#  Cabeçalho de seção: cada uma é uma etapa do pipeline
# ══════════════════════════════════════════════════════════════
def section(index: int, stage: dict, total: int) -> str:
    H = 66
    title_w = text_w(stage["title"], 24, "serif")
    body = [
        f'<rect x="1" y="14" width="44" height="36" rx="6" fill="{PANEL_HI}" stroke="{COPPER}" stroke-width="1.2"/>',
        text(23, 37, f"{index:02d}", size=14, fill=COPPER, kind="mono", weight=700, anchor="middle"),
        text(62, 41, stage["title"], size=24, kind="serif", weight=700),
        text(62 + title_w + 16, 40, f'/ job: {stage["id"]}', size=12, fill=DIM, kind="mono"),
        text(W - 4, 33, f"etapa {index}/{total}", size=11, fill=DIM, kind="mono", anchor="end"),
    ]
    seg_w, gap = 12, 4
    start = W - 4 - total * seg_w - (total - 1) * gap
    for i in range(total):
        color = COPPER if i < index else LINE
        body.append(f'<rect x="{start + i * (seg_w + gap)}" y="41" width="{seg_w}" height="4" rx="2" fill="{color}"/>')
    body.append(f'<line x1="0" y1="{H - 2}" x2="{W}" y2="{H - 2}" stroke="{LINE}" stroke-dasharray="2 5"/>')
    return document(W, H, "".join(body), title=stage["title"])


# ══════════════════════════════════════════════════════════════
#  Quem sou: texto + ficha técnica (estilo carimbo de planta)
# ══════════════════════════════════════════════════════════════
def about(cfg: dict) -> str:
    a = cfg["about"]
    lines = wrap(a["text"], 92)
    pad = 34
    y = 56
    body_txt = []
    for ln in lines:
        body_txt.append(text(pad, y, ln, size=16, fill=TEXT))
        y += 27
    y += 6
    body_txt.append(f'<line x1="{pad}" y1="{y}" x2="{pad + 46}" y2="{y}" stroke="{COPPER}" stroke-width="2"/>')
    y += 26

    grid_x, grid_w = pad, W - 2 * pad
    cols = 2
    cell_w = grid_w / cols
    cell_h = 62
    rows = math.ceil(len(a["sheet"]) / cols)
    grid_y = y
    # régua técnica no topo da ficha
    ticks = []
    for i in range(int(grid_w // 12) + 1):
        tx = grid_x + i * 12
        th = 6 if i % 5 == 0 else 3
        ticks.append(f'<line x1="{tx}" y1="{grid_y}" x2="{tx}" y2="{grid_y + th}" stroke="{DIM}" stroke-width="1"/>')
    cells = [f'<rect x="{grid_x}" y="{grid_y}" width="{grid_w}" height="{rows * cell_h}" '
             f'fill="none" stroke="{LINE}"/>']
    palette = [COPPER, AMBER, PATINA, MOSS, RUST, AMBER]
    for i, item in enumerate(a["sheet"]):
        r, c = divmod(i, cols)
        x = grid_x + c * cell_w
        cy = grid_y + r * cell_h
        if c:
            cells.append(f'<line x1="{x}" y1="{cy}" x2="{x}" y2="{cy + cell_h}" stroke="{LINE}"/>')
        if r:
            cells.append(f'<line x1="{x}" y1="{cy}" x2="{x + cell_w}" y2="{cy}" stroke="{LINE}"/>')
        cells.append(text(x + 18, cy + 25, item["label"].upper(), size=10.5,
                          fill=palette[i % len(palette)], kind="mono", weight=700, spacing=2))
        cells.append(text(x + 18, cy + 46, item["value"], size=14.5, fill=TEXT))
    H = int(grid_y + rows * cell_h + 34)
    body = panel(0.5, 0.5, W - 1, H - 1) + "".join(body_txt) + "".join(ticks) + "".join(cells)
    return document(W, H, body, title="Quem sou")


# ══════════════════════════════════════════════════════════════
#  Trajetória: linha do tempo
# ══════════════════════════════════════════════════════════════
def timeline(cfg: dict) -> str:
    events = cfg["timeline"]
    H = 232
    axis_y = 118
    x0, x1 = 104, W - 104
    n = len(events)
    xs = [x0 + i * (x1 - x0) / max(n - 1, 1) for i in range(n)]
    body = [panel(0.5, 0.5, W - 1, H - 1)]
    body.append(f'<line x1="44" y1="{axis_y}" x2="{xs[-2]}" y2="{axis_y}" stroke="{LINE}" stroke-width="2"/>')
    body.append(f'<line x1="{xs[-2]}" y1="{axis_y}" x2="{W - 46}" y2="{axis_y}" stroke="{AMBER}" '
                f'stroke-width="2" stroke-dasharray="4 5"/>')
    body.append(f'<path d="M{W - 50} {axis_y - 5} L{W - 42} {axis_y} L{W - 50} {axis_y + 5}" fill="none" '
                f'stroke="{AMBER}" stroke-width="2" stroke-linecap="round"/>')
    for i in range(0, int((W - 90) / 20)):
        tx = 44 + i * 20
        body.append(f'<line x1="{tx}" y1="{axis_y + 4}" x2="{tx}" y2="{axis_y + 8}" stroke="{LINE_SOFT}"/>')
    for i, (x, ev) in enumerate(zip(xs, events)):
        hl = ev.get("highlight")
        color = AMBER if hl else COPPER
        up = i % 2 == 0
        if up:
            body.append(f'<line x1="{x}" y1="{axis_y - 12}" x2="{x}" y2="{axis_y - 26}" stroke="{LINE}"/>')
            ys = (axis_y - 76, axis_y - 56, axis_y - 38)
        else:
            body.append(f'<line x1="{x}" y1="{axis_y + 12}" x2="{x}" y2="{axis_y + 26}" stroke="{LINE}"/>')
            ys = (axis_y + 46, axis_y + 66, axis_y + 84)
        if hl:
            body.append(f'<circle cx="{x}" cy="{axis_y}" r="9" fill="none" stroke="{AMBER}" stroke-width="1.5">'
                        '<animate attributeName="r" values="8;22" dur="2.4s" repeatCount="indefinite"/>'
                        '<animate attributeName="opacity" values=".9;0" dur="2.4s" repeatCount="indefinite"/></circle>')
        body.append(f'<circle cx="{x}" cy="{axis_y}" r="7" fill="{AMBER if hl else PANEL}" '
                    f'stroke="{color}" stroke-width="2"/>')
        body.append(text(x, ys[0], ev["date"].upper(), size=11, fill=color, kind="mono",
                         weight=700, anchor="middle", spacing=1.5))
        body.append(text(x, ys[1], ev["title"], size=13.5, fill=TEXT, weight=600, anchor="middle"))
        body.append(text(x, ys[2], ev.get("note", ""), size=12, fill=DIM, anchor="middle"))
    return document(W, H, "".join(body), title="Trajetória")


# ══════════════════════════════════════════════════════════════
#  Card de projeto com carimbo de status
# ══════════════════════════════════════════════════════════════
STATUS = {
    "obra": ("EM OBRA", AMBER),
    "ar": ("NO AR", MOSS),
    "entregue": ("ENTREGUE", PATINA),
}


def project_card(p: dict) -> str:
    CW, H = 430, 222
    accent = ACCENTS.get(p.get("color", "copper"), COPPER)
    label, scolor = STATUS.get(p.get("status", "obra"), STATUS["obra"])
    body = [panel(0.5, 0.5, CW - 1, H - 1)]
    body.append(f'<rect x="1.5" y="18" width="4" height="{H - 36}" rx="2" fill="{accent}"/>')
    body.append(text(26, 42, p["kicker"].upper(), size=10.5, fill=accent, kind="mono",
                     weight=700, spacing=2))
    body.append(text(26, 78, p["title"], size=26, kind="serif", weight=700))

    # carimbo
    sw = text_w(label, 13, "mono") + len(label) * 3 + 28
    sx, sy = CW - 30 - sw, 34
    body.append(
        f'<g filter="url(#stamp)" opacity="0.9" transform="rotate(-8 {sx + sw / 2} {sy + 17})">'
        f'<rect x="{sx}" y="{sy}" width="{sw}" height="34" rx="4" fill="none" stroke="{scolor}" stroke-width="2.2"/>'
        f'<rect x="{sx + 4}" y="{sy + 4}" width="{sw - 8}" height="26" rx="2" fill="none" stroke="{scolor}" stroke-width="1"/>'
        + text(sx + sw / 2, sy + 22, label, size=13, fill=scolor, kind="mono", weight=800,
               anchor="middle", spacing=3)
        + "</g>"
    )

    y = 108
    for ln in wrap(p["description"], 54)[:3]:
        body.append(text(26, y, ln, size=13.5, fill=MUTED))
        y += 20
    body.append(f'<line x1="26" y1="172" x2="{CW - 26}" y2="172" stroke="{LINE}" stroke-dasharray="2 5"/>')

    tx = 26
    for tag in p.get("tags", []):
        tw = text_w(tag, 11, "mono") + 18
        body.append(f'<rect x="{tx}" y="184" width="{tw}" height="22" rx="4" fill="{PANEL_HI}" stroke="{LINE}"/>')
        body.append(text(tx + tw / 2, 199, tag, size=11, fill=TEXT, kind="mono", anchor="middle"))
        tx += tw + 6

    vis = "privado" if p.get("private") else "público"
    vx = CW - 28
    body.append(text(vx, 199, vis, size=10.5, fill=DIM, kind="mono", anchor="end"))
    lx = vx - text_w(vis, 10.5, "mono") - 14
    if p.get("private"):
        body.append(f'<rect x="{lx - 4}" y="192" width="9" height="7" rx="1.5" fill="{DIM}"/>'
                    f'<path d="M{lx - 2} 192 v-2.5 a2.5 2.5 0 0 1 5 0 v2.5" fill="none" stroke="{DIM}" stroke-width="1.4"/>')
    else:
        body.append(f'<circle cx="{lx + .5}" cy="195.5" r="3.5" fill="{MOSS}"/>')
    return document(CW, H + 10, "".join(body), defs=STAMP_DEF, title=p["title"])  # +10: respiro entre linhas de cards


# ══════════════════════════════════════════════════════════════
#  Caixa de ferramentas: gavetas com a stack
# ══════════════════════════════════════════════════════════════
def _chips_layout(items, max_w, size=12):
    rows, row, row_w = [], [], 0.0
    for it in items:
        w = text_w(it, size, "mono") + 20
        if row and row_w + w > max_w:
            rows.append(row)
            row, row_w = [], 0.0
        row.append((it, w))
        row_w += w + 6
    if row:
        rows.append(row)
    return rows


def toolbox(cfg: dict) -> str:
    drawers = cfg["toolbox"]
    cols, gap = 3, 14
    dw = (W - (cols - 1) * gap) / cols
    inner = dw - 36
    layouts = [_chips_layout(d["items"], inner) for d in drawers]
    row_heights = []
    for r in range(math.ceil(len(drawers) / cols)):
        chunk = layouts[r * cols:(r + 1) * cols]
        row_heights.append(max(70 + len(lay) * 32 for lay in chunk) + 8)
    H = int(sum(row_heights) + gap * (len(row_heights) - 1)) + 2
    accents = [COPPER, AMBER, PATINA, MOSS, RUST, AMBER]
    body = []
    y = 1
    for r, rh in enumerate(row_heights):
        for c in range(cols):
            i = r * cols + c
            if i >= len(drawers):
                break
            d, lay = drawers[i], layouts[i]
            x = c * (dw + gap) + 0.5
            body.append(panel(x, y, dw - 1, rh, rx=10, rivets=False))
            body.append(f'<rect x="{x + dw / 2 - 24}" y="{y + 9}" width="48" height="6" rx="3" fill="{LINE}"/>')
            body.append(text(x + 18, y + 44, d["name"], size=17, kind="serif", weight=700))
            body.append(text(x + dw - 18, y + 43, f'{len(d["items"]):02d}', size=11, fill=DIM,
                             kind="mono", anchor="end"))
            body.append(f'<line x1="{x + 18}" y1="{y + 54}" x2="{x + 48}" y2="{y + 54}" '
                        f'stroke="{accents[i % len(accents)]}" stroke-width="2"/>')
            cy = y + 68
            for row in lay:
                cx = x + 18
                for it, w in row:
                    body.append(f'<rect x="{cx}" y="{cy}" width="{w}" height="24" rx="4" fill="{PANEL_HI}" stroke="{LINE}"/>')
                    body.append(text(cx + w / 2, cy + 16, it, size=12, fill=TEXT, kind="mono", anchor="middle"))
                    cx += w + 6
                cy += 32
        y += rh + gap
    return document(W, H, "".join(body), title="Caixa de ferramentas")


# ══════════════════════════════════════════════════════════════
#  Livro de registros + linguagens
# ══════════════════════════════════════════════════════════════
def ledger(stats: dict) -> str:
    H = 330
    body = [panel(0.5, 0.5, W - 1, H - 1)]
    # margem de caderno contábil
    body.append(f'<line x1="22" y1="20" x2="22" y2="{H - 20}" stroke="{RUST}" stroke-opacity=".45"/>')
    body.append(f'<line x1="25" y1="20" x2="25" y2="{H - 20}" stroke="{RUST}" stroke-opacity=".25"/>')
    body.append(text(40, 42, "LIVRO DE REGISTROS · ÚLTIMOS 12 MESES", size=11, fill=COPPER,
                     kind="mono", weight=700, spacing=2))
    rows = [
        ("Contribuições", _num(stats["total"])),
        ("Commits (com privados)", _num(stats["commits"])),
        ("Pull requests", _num(stats["prs"])),
        ("Revisões de código", _num(stats["reviews"])),
        ("Repositórios", f'{stats["repos"]}'),
        ("Dias ativos", f'{stats["active_days"]}'),
        ("Maior sequência", f'{stats["best_streak"]} dias'),
        ("Sequência atual", f'{stats["current_streak"]} dias'),
    ]
    lx, rx = 40, 420
    y = 80
    for label, value in rows:
        body.append(f'<line x1="{lx}" y1="{y + 9}" x2="{rx}" y2="{y + 9}" stroke="{LINE_SOFT}"/>')
        body.append(text(lx, y, label, size=14.5, fill=TEXT))
        lw = text_w(label, 14.5)
        vw = text_w(value, 19, "serif")
        body.append(f'<line x1="{lx + lw + 10}" y1="{y - 4}" x2="{rx - vw - 10}" y2="{y - 4}" '
                    f'stroke="{DIM}" stroke-dasharray="1 5" stroke-linecap="round"/>')
        body.append(text(rx, y + 1, value, size=19, fill=AMBER, kind="serif", weight=700, anchor="end"))
        y += 29

    # linguagens
    gx, gw = 480, W - 480 - 40
    body.append(f'<line x1="450" y1="34" x2="450" y2="{H - 34}" stroke="{LINE}" stroke-dasharray="2 5"/>')
    body.append(text(gx, 42, "LINGUAGENS · POR VOLUME DE CÓDIGO", size=11, fill=COPPER,
                     kind="mono", weight=700, spacing=2))
    colors = [COPPER, AMBER, PATINA, MOSS, RUST, "#8d7a65", DIM]
    y = 78
    for i, (name, pct) in enumerate(stats["languages"]):
        body.append(text(gx, y, name, size=14, fill=TEXT))
        body.append(text(gx + gw, y, f"{pct * 100:.1f}%", size=12, fill=MUTED, kind="mono", anchor="end"))
        body.append(f'<rect x="{gx}" y="{y + 8}" width="{gw}" height="6" rx="3" fill="{LINE_SOFT}"/>')
        bw_ = max(gw * pct, 4)
        body.append(f'<rect x="{gx}" y="{y + 8}" width="{bw_:.1f}" height="6" rx="3" '
                    f'fill="{colors[i % len(colors)]}">{_grow("width", 0, bw_, i * .12)}</rect>')
        y += 33

    src = ("dados de exemplo · rode o workflow para puxar os reais" if stats["source"] == "demo"
           else "fonte: API do GitHub · inclui repositórios privados" if stats["private_repos"]
           else "fonte: API do GitHub · só repositórios públicos")
    body.append(text(40, H - 22, f'{src} · {stats["updated"].strftime("%d/%m/%Y %H:%M")}',
                     size=10.5, fill=DIM, kind="mono"))
    return document(W, H, "".join(body), title="Livro de registros")


# ══════════════════════════════════════════════════════════════
#  Anéis de crescimento (um por mês) + ritmo da semana
# ══════════════════════════════════════════════════════════════
def _ring_path(cx, cy, r, steps=96):
    pts = []
    for k in range(steps):
        t = 2 * math.pi * k / steps
        rr = r * (1 + 0.028 * math.sin(3 * t + 0.7) + 0.016 * math.sin(5 * t + 2.1)
                  + 0.008 * math.sin(9 * t + 0.3))
        pts.append(f"{cx + rr * math.cos(t):.1f},{cy + rr * math.sin(t):.1f}")
    return "M" + " L".join(pts) + " Z"


def rings(stats: dict) -> str:
    H = 380
    months = stats["months"]
    counts = [c for _, c in months]
    total = sum(counts) or 1
    cx, cy = 205, 202
    pith, r_max = 9, 132
    n = len(counts)
    base = 3.0
    room = (r_max - pith) - base * n
    radii = []
    r = pith
    for c in counts:
        r += base + room * c / total
        radii.append(r)

    body = [panel(0.5, 0.5, W - 1, H - 1)]
    body.append(text(32, 42, "ANÉIS DE CRESCIMENTO · 12 MESES", size=11, fill=COPPER, kind="mono",
                     weight=700, spacing=2))
    # casca
    body.append(f'<path d="{_ring_path(cx, cy, r_max + 9)}" fill="#3a281c" stroke="#24180f" stroke-width="2"/>')
    # anéis de fora para dentro (o mais recente por fora)
    for i in range(n - 1, -1, -1):
        body.append(f'<path d="{_ring_path(cx, cy, radii[i])}" fill="{WOOD[(i % 2) * 2 + (i // 4) % 2]}" '
                    f'stroke="#2c1c11" stroke-width="1.3"/>')
    body.append(f'<circle cx="{cx}" cy="{cy}" r="{pith}" fill="#c08a5a"/>')
    body.append(f'<path d="{_ring_path(cx, cy, r_max + 9)}" fill="#000" filter="url(#grain)" opacity=".9"/>')
    # rachadura
    ang = math.radians(208)
    crack = [(cx + 6 * math.cos(ang), cy + 6 * math.sin(ang))]
    for k, rr in enumerate((38, 66, 92, 114, r_max - 6)):
        jitter = math.radians(4 if k % 2 else -4)
        crack.append((cx + rr * math.cos(ang + jitter), cy + rr * math.sin(ang + jitter)))
    body.append('<polyline points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in crack)
                + '" fill="none" stroke="#1a110a" stroke-width="2" stroke-linejoin="round"/>')
    # varredura (o lado tecnológico)
    body.append(f'<g><animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" '
                f'to="360 {cx} {cy}" dur="7s" repeatCount="indefinite"/><line x1="{cx}" y1="{cy}" x2="{cx + r_max + 9}" y2="{cy}" '
                f'stroke="{PATINA}" stroke-width="2" stroke-opacity=".85"/>'
                f'<circle cx="{cx + r_max + 9}" cy="{cy}" r="3" fill="{PATINA}"/></g>')

    # anotações
    peak = max(range(n), key=lambda i: counts[i])
    notes = [
        (peak, "pico", 104),
        (n - 1, "mês atual", 202),
        (0, "início", 300),
    ]
    if peak == n - 1:
        notes = [(n - 1, "mês atual · pico", 150), (0, "início", 280)]
    lx = 366
    for idx, sub, ly in notes:
        inner = radii[idx - 1] if idx > 0 else pith
        mid = (inner + radii[idx]) / 2
        a = math.atan2(ly - cy, lx - cx)
        px, py = cx + mid * math.cos(a), cy + mid * math.sin(a)
        body.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.6" fill="{AMBER}"/>')
        body.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{lx - 6}" y2="{ly - 4}" stroke="{AMBER}" '
                    f'stroke-width="1" stroke-opacity=".8"/>')
        body.append(text(lx, ly, f"{_month_label(months[idx][0])} · {counts[idx]}", size=12,
                         fill=TEXT, kind="mono", weight=700))
        body.append(text(lx, ly + 16, sub, size=11.5, fill=DIM))

    # ritmo da semana
    gx = 490
    body.append(f'<line x1="466" y1="34" x2="466" y2="{H - 34}" stroke="{LINE}" stroke-dasharray="2 5"/>')
    body.append(text(gx, 42, "RITMO DA SEMANA", size=11, fill=COPPER, kind="mono", weight=700, spacing=2))
    wk = stats["weekdays"]
    mx = max(wk) or 1
    base_y, bar_h = 262, 160
    step = (W - 40 - gx) / 7
    bw = 26
    for i, v in enumerate(wk):
        bx = gx + i * step + (step - bw) / 2
        hh = max(bar_h * v / mx, 3)
        color = "url(#cu)" if v == mx else "url(#cu2)"
        body.append(f'<rect x="{bx:.1f}" y="{base_y - bar_h}" width="{bw}" height="{bar_h}" rx="4" fill="{LINE_SOFT}"/>')
        body.append(f'<rect x="{bx:.1f}" y="{base_y - hh:.1f}" width="{bw}" height="{hh:.1f}" rx="4" '
                    f'fill="{color}">{_grow("height", 0, hh, i * .08)}'
                    f'{_grow("y", base_y, base_y - hh, i * .08)}</rect>')
        body.append(text(bx + bw / 2, base_y - hh - 8, _num(v), size=10.5, fill=MUTED, kind="mono",
                         anchor="middle"))
        body.append(text(bx + bw / 2, base_y + 20, WEEKDAYS_PT[i], size=11.5,
                         fill=TEXT if v == mx else DIM, kind="mono", anchor="middle"))
    best_day = WEEKDAYS_FULL[wk.index(mx)]
    body.append(text(gx, base_y + 58, f"Dia mais produtivo: {best_day}", size=14, fill=TEXT))
    body.append(text(gx, base_y + 80, "cada anel é um mês: quanto mais largo, mais código",
                     size=12, fill=DIM))

    defs = (f'<linearGradient id="cu" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{COPPER}"/>'
            f'<stop offset="1" stop-color="{AMBER}"/></linearGradient>'
            f'<linearGradient id="cu2" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#7d4526"/>'
            f'<stop offset="1" stop-color="{COPPER}"/></linearGradient>')
    return document(W, H, "".join(body), defs=defs, title="Atividade")


# ══════════════════════════════════════════════════════════════
#  Rodapé
# ══════════════════════════════════════════════════════════════
def footer(cfg: dict, stats: dict) -> str:
    H = 120
    body = [
        f'<line x1="40" y1="20" x2="{W / 2 - 16}" y2="20" stroke="{LINE}"/>',
        f'<line x1="{W / 2 + 16}" y1="20" x2="{W - 40}" y2="20" stroke="{LINE}"/>',
        f'<path d="M{W / 2} 14 l6 6 l-6 6 l-6 -6 z" fill="{COPPER}"/>',
        text(W / 2, 62, f'“{cfg["footer_quote"]}”', size=17, fill=MUTED, kind="serif",
             anchor="middle", extra='font-style="italic"'),
        text(W / 2, 96, f'{cfg["footer_sign"].upper()} · {_fmt_date(stats["updated"])}', size=10.5,
             fill=DIM, kind="mono", anchor="middle", spacing=2),
    ]
    return document(W, H, "".join(body), title="Rodapé")
