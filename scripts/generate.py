"""Gera todos os SVGs do perfil em assets/generated/.

Uso:
    python scripts/generate.py            # usa GH_TOKEN se houver, senão dados de exemplo
    python scripts/generate.py --demo     # força dados de exemplo
"""
from __future__ import annotations

import argparse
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
        "timeline.svg": c.timeline(cfg),
        "toolbox.svg": c.toolbox(cfg),
        "ledger.svg": c.ledger(stats),
        "rings.svg": c.rings(stats),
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

    print(f"{len(files)} SVGs gerados em {OUT.relative_to(ROOT)} "
          f"(dados: {stats['source']}, {stats['total']} contribuições)")


if __name__ == "__main__":
    main()
