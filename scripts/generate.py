"""Gera os tiles SVG do perfil e monta o README.md (bento grid).

Uso:
    python scripts/generate.py            # usa GH_TOKEN se houver, senão dados de exemplo
    python scripts/generate.py --demo     # força dados de exemplo

O README é escrito por este script a partir do profile.yml: não edite o
README à mão, porque a próxima execução sobrescreve.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import sys
from pathlib import Path
from urllib.parse import quote

import yaml

sys.path.insert(0, str(Path(__file__).parent))

import components as c  # noqa: E402
from github_data import load  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "generated"
PCT = {c.THIRD: "32.9%", c.TWO_THIRDS: "66.3%", c.HALF: "49.7%", c.FULL: "100%"}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true", help="usa dados de exemplo")
    args = ap.parse_args()

    cfg = yaml.safe_load((ROOT / "profile.yml").read_text(encoding="utf-8"))
    stats = load(cfg["github_user"], force_demo=args.demo)

    files: dict[str, str] = {}
    rows: list[list[tuple[str, int, str, str | None]]] = []  # (arquivo, largura, alt, link)

    def add(name, svg, width, alt, link=None):
        files[name] = svg
        return (name, width, alt, link)

    h = cfg["header"]
    rows.append([
        add("hero.svg", c.hero(cfg, stats), c.TWO_THIRDS, f'{h["name"]} · {h["role"]} · {h["stack_line"]}'),
        add("metrics.svg", c.metrics(stats), c.THIRD,
            f'{stats["total"]} contribuições e {stats["active_days"]} dias ativos nos últimos 12 meses'),
    ])

    ah = max(c.about_height(cfg), c.sheet_height(cfg))
    rows.append([
        add("about.svg", c.about(cfg, ah), c.HALF, " ".join(cfg["about"]["text"].split())),
        add("now.svg", c.sheet(cfg, ah), c.HALF,
            " · ".join(f'{i["label"]}: {i["value"]}' for i in cfg["about"]["sheet"])),
    ])

    projects = [p for p in cfg["projects"] if p.get("show", True)]
    featured = next((p for p in projects if p.get("featured")), projects[0])
    rest = [p for p in projects if p is not featured]

    def proj(p, big=False):
        svg = c.project_featured(p) if big else c.project_small(p)
        width = c.TWO_THIRDS if big else c.THIRD
        return add(f'project-{p["slug"]}.svg', svg, width, f'{p["title"]} — {" ".join(p["description"].split())}',
                   p.get("url"))

    rows.append([proj(featured, big=True)] + ([proj(rest[0])] if rest else []))
    for i in range(1, len(rest), 3):
        rows.append([proj(p) for p in rest[i:i + 3]])

    rows.append([
        add("chart.svg", c.chart(stats), c.TWO_THIRDS, "Contribuições por mês nos últimos 12 meses"),
        add("languages.svg", c.languages(stats), c.THIRD,
            "Linguagens: " + ", ".join(f"{n} {p * 100:.0f}%" for n, p in stats["languages"])),
    ])
    rows.append([
        add("stack.svg", c.stack(cfg), c.FULL,
            "Stack: " + "; ".join(f'{t["name"]}: {", ".join(t["items"])}' for t in cfg["toolbox"])),
    ])
    files["footer.svg"] = c.footer(cfg, stats)

    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.svg"):
        if old.name not in files:
            old.unlink()
    for name, svg in files.items():
        (OUT / name).write_text(svg, encoding="utf-8")

    (ROOT / "README.md").write_text(build_readme(cfg, rows), encoding="utf-8")
    print(f"{len(files)} SVGs gerados em {OUT.relative_to(ROOT)} "
          f"(dados: {stats['source']}, {stats['total']} contribuições)")


def _src(name: str) -> str:
    """Caminho com ?v=<hash>: o GitHub guarda imagens em cache pela URL."""
    v = hashlib.sha1((OUT / name).read_bytes()).hexdigest()[:8]
    return f"assets/generated/{name}?v={v}"


def _esc(s: str) -> str:
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def _logo(contact: dict) -> str:
    """Logo do badge: um ícone do simple-icons pelo nome, ou um SVG próprio
    (logo_file) para marcas que o simple-icons não tem, como o LinkedIn."""
    if contact.get("logo_file"):
        svg = (ROOT / contact["logo_file"]).read_bytes()
        data = "data:image/svg+xml;base64," + base64.b64encode(svg).decode()
        return "logo=" + quote(data, safe="")
    return f'logo={contact["logo"]}&logoColor=34d399'


def build_readme(cfg: dict, rows) -> str:
    out = [
        "<!--",
        "  README gerado por scripts/generate.py a partir de profile.yml.",
        "  Não edite à mão: o GitHub Actions sobrescreve este arquivo todo dia.",
        "-->",
        "",
        '<p align="center">',
    ]
    for r, row in enumerate(rows):
        for name, width, alt, link in row:
            img = f'<img src="{_src(name)}" width="{PCT[width]}" alt="{_esc(alt)}" />'
            out.append(f'  <a href="{link}">{img}</a>' if link else f"  {img}")
        if r < len(rows) - 1:
            out.append("  <br />")
    out.append("</p>")
    out.append("")
    out.append('<p align="center">')
    for c_ in cfg.get("contacts", []):
        out.append(f'  <a href="{c_["url"]}"><img src="https://img.shields.io/badge/{quote(c_["label"])}-161b22'
                   f'?style=for-the-badge&{_logo(c_)}" alt="{_esc(c_["label"])}" /></a>')
    out.append("</p>")
    out.append("")
    out.append(f'<img src="{_src("footer.svg")}" width="100%" alt="{_esc(cfg["footer_sign"])}" />')
    out.append("")
    return "\n".join(out)


if __name__ == "__main__":
    main()
