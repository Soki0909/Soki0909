"""GitHub での活動の図（assets/readme/stats-*.svg）を作る。GitHub Actions で毎日実行する。

    GITHUB_TOKEN=... python scripts/readme/stats.py

既製の統計カードは言語ごとに色が付き、README の白黒の見た目から浮くため、同じ版・配色で自前に描く。
"""

from __future__ import annotations

import json
import os
import urllib.request
from collections import Counter

from common import OUT, THEMES, TIERS, Svg, Theme, Tier, check, f

USER = "Soki0909"

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar { totalContributions }
      restrictedContributionsCount
      commitContributionsByRepository(maxRepositories: 100) {
        repository { isPrivate }
        contributions { totalCount }
      }
    }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
      totalCount
      nodes { languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } } }
    }
    repositoriesContributedTo(contributionTypes: [COMMIT], includeUserRepositories: false, first: 100) {
      nodes { isPrivate languages(first: 10, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } } }
    }
  }
}
"""

TOP = 6
# 言語の棒の濃さ（文字色の不透明度）。色ではなく濃淡で分ける
SHADES = [1.0, 0.72, 0.5, 0.34, 0.22, 0.13, 0.07]


def fetch() -> dict:
    token = os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(f"GraphQL error: {data['errors']}")
    u = data["data"]["user"]
    langs: Counter[str] = Counter()
    repos = u["repositories"]["nodes"] + [r for r in u["repositoriesContributedTo"]["nodes"] if not r["isPrivate"]]
    for r in repos:
        for e in r["languages"]["edges"]:
            langs[e["node"]["name"]] += e["size"]
    total = sum(langs.values()) or 1
    top = [(n, s / total) for n, s in langs.most_common(TOP)]
    rest = 1 - sum(p for _, p in top)
    if rest > 0.005:
        top.append(("その他", rest))
    # 非公開の活動は数えない（トークンの持ち主によって非公開分が含まれるため、公開分だけに絞る）
    cc = u["contributionsCollection"]
    public_commits = sum(
        r["contributions"]["totalCount"] for r in cc["commitContributionsByRepository"] if not r["repository"]["isPrivate"]
    )
    return {
        "contributions": cc["contributionCalendar"]["totalContributions"] - cc["restrictedContributionsCount"],
        "commits": public_commits,
        "repos": u["repositories"]["totalCount"],
        "langs": top,
    }


def render(tier: Tier, theme: Theme, d: dict) -> str:
    svg = Svg(tier, theme)
    W = tier.width
    size = tier.base
    big = 30 if tier.kind != "narrow" else 26
    nums = [
        ("コントリビューション", "過去1年・公開分", d["contributions"]),
        ("コミット", "過去1年・公開分", d["commits"]),
        ("公開リポジトリ", "フォークを除く", d["repos"]),
    ]
    y = 22
    if tier.kind == "narrow":
        for label, sub, v in nums:
            svg.text(0, y + big * 0.8, label, color=theme.muted, weight=600)
            svg.text(0, y + big * 0.8 + 22, sub, color=theme.muted)
            svg.text(W, y + big * 0.85, f"{v:,}", size=big, weight=700, anchor="end", mono=True)
            y += big + 34
            svg.hline(y - 12)
    else:
        cw = W / 3
        for k, (label, sub, v) in enumerate(nums):
            x = k * cw
            if k:
                svg.add(f'<rect x="{f(x - 12)}" y="{f(y)}" width="1" height="{f(big + 56)}" fill="{theme.line}"/>')
            svg.text(x, y + big * 0.85, f"{v:,}", size=big, weight=700, mono=True)
            svg.text(x, y + big + 22, label, weight=600)
            svg.text(x, y + big + 46, sub, color=theme.muted)
        y += big + 66
    y += 18

    svg.text(0, y + size, "よく使う言語", weight=600)
    note = "コミットした公開リポジトリのコード量"
    if tier.kind == "narrow":
        svg.text(0, y + size + 24, note, color=theme.muted)
        y += 24
    else:
        svg.text(W, y + size, note, color=theme.muted, anchor="end")
    y += size + 14

    # 言語の棒（濃淡で分ける）
    bar_h = 12
    x = 0.0
    for k, (_, p) in enumerate(d["langs"]):
        w = W * p
        svg.add(f'<rect x="{f(x)}" y="{f(y)}" width="{f(max(w - 2, 1))}" height="{bar_h}" fill="{theme.fg}" fill-opacity="{SHADES[k]}"/>')
        x += w
    y += bar_h + 14

    # 凡例
    cols = 3 if tier.kind == "wide" else (1 if tier.width < 340 else 2)  # xs は凡例が詰まるので 1 列
    cw = W / cols
    for k, (name, p) in enumerate(d["langs"]):
        cx = (k % cols) * cw
        cy = y + (k // cols) * (size + 14) + size
        svg.add(f'<rect x="{f(cx)}" y="{f(cy - size * 0.72)}" width="10" height="10" fill="{theme.fg}" fill-opacity="{SHADES[k]}"/>')
        svg.text(cx + 18, cy, name)
        svg.text(cx + cw - 18, cy, f"{p * 100:.1f}%", color=theme.muted, anchor="end", mono=True)
    rows = (len(d["langs"]) + cols - 1) // cols
    h = y + rows * (size + 14) + 8
    langs = "、".join(f"{n} {p * 100:.1f}%" for n, p in d["langs"])
    alt = (f"GitHub での活動：過去1年のコントリビューション {d['contributions']:,}、コミット {d['commits']:,}、"
           f"公開リポジトリ {d['repos']}。よく使う言語：{langs}")
    return svg.render(h, alt)


def main() -> None:
    d = fetch()
    OUT.mkdir(parents=True, exist_ok=True)
    for t in TIERS:
        for th in THEMES:
            (OUT / f"stats-{t.name}-{th.name}.svg").write_text(render(t, th, d), encoding="utf-8")
    check(["stats"])
    print(f"contributions={d['contributions']} commits={d['commits']} repos={d['repos']} langs={len(d['langs'])}")


if __name__ == "__main__":
    main()
