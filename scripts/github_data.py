"""Coleta os números do perfil pela API GraphQL do GitHub.

Com um token pessoal (secret PROFILE_TOKEN, escopo `repo` + `read:user`)
entram também os repositórios e contribuições privadas. Sem token, ou com
--demo, gera dados de exemplo para você ver o layout localmente.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import random
import urllib.request
from collections import Counter, defaultdict

API = "https://api.github.com/graphql"

QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions
      restrictedContributionsCount
      totalPullRequestContributions
      totalIssueContributions
      totalPullRequestReviewContributions
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
    repositories(ownerAffiliations: [OWNER, ORGANIZATION_MEMBER, COLLABORATOR],
                 isFork: false, first: 100,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        isPrivate
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
  }
}
"""

# Linguagens que inflam a conta mas não dizem muito do trabalho.
IGNORED_LANGS = {"HTML", "CSS", "SCSS", "Jupyter Notebook", "Dockerfile",
                 "Makefile", "Shell", "Batchfile", "PowerShell", "Procfile"}


def _post(token: str, payload: dict) -> dict:
    req = urllib.request.Request(
        API,
        data=json.dumps(payload).encode(),
        headers={"Authorization": f"bearer {token}",
                 "Content-Type": "application/json",
                 "User-Agent": "profile-generator"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        body = json.loads(resp.read())
    if body.get("errors"):
        raise RuntimeError(body["errors"])
    return body["data"]


def fetch(login: str, token: str) -> dict:
    now = dt.datetime.now(dt.timezone.utc)
    start = now - dt.timedelta(days=365)
    data = _post(token, {"query": QUERY, "variables": {
        "login": login,
        "from": start.isoformat(),
        "to": now.isoformat(),
    }})["user"]

    cc = data["contributionsCollection"]
    days = [(d["date"], d["contributionCount"])
            for w in cc["contributionCalendar"]["weeks"]
            for d in w["contributionDays"]]

    lang_bytes: Counter = Counter()
    lang_color: dict[str, str] = {}
    stars = 0
    private = 0
    for repo in data["repositories"]["nodes"]:
        stars += repo["stargazerCount"]
        private += repo["isPrivate"]
        for e in repo["languages"]["edges"]:
            name = e["node"]["name"]
            if name in IGNORED_LANGS:
                continue
            lang_bytes[name] += e["size"]
            lang_color[name] = e["node"]["color"] or "#888888"

    return summarize(
        days=days,
        commits=cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
        prs=cc["totalPullRequestContributions"],
        reviews=cc["totalPullRequestReviewContributions"],
        issues=cc["totalIssueContributions"],
        repos=data["repositories"]["totalCount"],
        private_repos=private,
        stars=stars,
        lang_bytes=lang_bytes,
        source="api",
    )


def demo(seed: int = 26) -> dict:
    """Dados inventados, só para pré-visualizar o layout."""
    rnd = random.Random(seed)
    today = dt.date.today()
    days = []
    for i in range(364, -1, -1):
        d = today - dt.timedelta(days=i)
        month_boost = 1.0 + 1.4 * (d.month in (9, 10, 11, 12))
        weekday_factor = 0.45 if d.weekday() >= 5 else 1.0
        active = rnd.random() < 0.42 * weekday_factor * month_boost
        count = int(rnd.expovariate(1 / 5) * month_boost) + 1 if active else 0
        days.append((d.isoformat(), count))
    langs = Counter({"TypeScript": 41, "Python": 24, "C#": 13, "Go": 9,
                     "JavaScript": 7, "Dart": 4, "PHP": 2})
    return summarize(days=days, commits=int(sum(c for _, c in days) * 0.86),
                     prs=38, reviews=21, issues=12, repos=48, private_repos=19,
                     stars=9, lang_bytes=langs, source="demo")


def summarize(*, days, commits, prs, reviews, issues, repos, private_repos,
              stars, lang_bytes, source) -> dict:
    days = sorted(days)
    total = sum(c for _, c in days)
    active_days = sum(1 for _, c in days if c > 0)

    # maior sequência e sequência atual
    best = cur = 0
    for _, c in days:
        cur = cur + 1 if c > 0 else 0
        best = max(best, cur)
    current = 0
    for _, c in reversed(days):
        if c > 0:
            current += 1
        elif current == 0:
            continue  # hoje ainda sem commit não zera a sequência
        else:
            break

    # meses (do mais antigo ao mais recente) e dias da semana
    months: dict[str, int] = defaultdict(int)
    weekdays = [0] * 7
    for date, c in days:
        d = dt.date.fromisoformat(date)
        months[d.strftime("%Y-%m")] += c
        weekdays[d.weekday()] += c
    month_list = sorted(months.items())[-12:]

    total_bytes = sum(lang_bytes.values()) or 1
    top = lang_bytes.most_common(6)
    langs = [(name, size / total_bytes) for name, size in top]
    rest = 1 - sum(p for _, p in langs)
    if rest > 0.005:
        langs.append(("Outras", rest))

    return {
        "source": source,
        "total": total,
        "commits": commits,
        "prs": prs,
        "reviews": reviews,
        "issues": issues,
        "repos": repos,
        "private_repos": private_repos,
        "stars": stars,
        "active_days": active_days,
        "best_streak": best,
        "current_streak": current,
        "months": month_list,
        "weekdays": weekdays,
        "languages": langs,
        "updated": dt.datetime.now(dt.timezone(dt.timedelta(hours=-3))),
    }


def load(login: str, force_demo: bool = False) -> dict:
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if force_demo or not token:
        return demo()
    return fetch(login, token)
