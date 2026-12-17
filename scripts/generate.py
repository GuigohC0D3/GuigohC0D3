"""Gera todos os SVGs do perfil em assets/generated/.

Uso:
    python scripts/generate.py            # usa GH_TOKEN se houver, senão dados de exemplo
    python scripts/generate.py --demo     # força dados de exemplo
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))

import components as c  # noqa: E402
from github_data import load  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "generated"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo", action="store_true", help="usa dados de exemplo")
    args = ap.parse_args()

    cfg = yaml.safe_load((ROOT / "profile.yml").read_text(encoding="utf-8"))
    stats = load(cfg["github_user"], force_demo=args.demo)

    OUT.mkdir(parents=True, exist_ok=True)
    files = {
        "header.svg": c.header(cfg, stats),
        "about.svg": c.about(cfg),
        "toolbox.svg": c.toolbox(cfg),
        "activity.svg": c.activity(stats),
        "footer.svg": c.footer(cfg, stats),
    }
    total = len(cfg["stages"])
    for i, stage in enumerate(cfg["stages"], start=1):
        files[f"stage-{i:02d}-{stage['id']}.svg"] = c.section(i, stage, total)
    for p in cfg["projects"]:
        files[f"project-{p['slug']}.svg"] = c.project_card(p)

    # remove cards de projetos que saíram do profile.yml
    for old in OUT.glob("*.svg"):
        if old.name not in files:
            old.unlink()
    for name, svg in files.items():
        (OUT / name).write_text(svg, encoding="utf-8")

    bust_readme_cache()

    print(f"{len(files)} SVGs gerados em {OUT.relative_to(ROOT)} "
          f"(dados: {stats['source']}, {stats['total']} contribuições)")


def bust_readme_cache() -> None:
    """Põe ?v=<hash> em cada SVG do README.

    O GitHub guarda imagens em cache pela URL; com o hash na URL, toda
    mudança num SVG aparece no perfil na hora.
    """
    readme = ROOT / "README.md"
    if not readme.exists():
        return
    src = readme.read_text(encoding="utf-8")

    def repl(m: re.Match) -> str:
        f = OUT / m.group(1)
        if not f.exists():
            return m.group(0)
        v = hashlib.sha1(f.read_bytes()).hexdigest()[:8]
        return f"assets/generated/{m.group(1)}?v={v}"

    out = re.sub(r"assets/generated/([\w.-]+\.svg)(?:\?v=[0-9a-f]+)?", repl, src)
    if out != src:
        readme.write_text(out, encoding="utf-8")


if __name__ == "__main__":
    main()
