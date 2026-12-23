"""GitHub での活動の図（assets/readme/stats-*.svg）を作る。GitHub Actions で毎日実行する。

    GITHUB_TOKEN=... python scripts/readme/stats.py

既製の統計カードは README の白黒の見た目から浮くため、同じ版・配色で自前に描く。
"""

from __future__ import annotations

import json
import os
import urllib.request
from datetime import date, timedelta

from common import OUT, THEMES, TIERS, Svg, Theme, Tier, check, f, text_w, wrap

USER = "Soki0909"

DAYS = "contributionCalendar { weeks { contributionDays { date contributionCount } } }"

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionYears
      restrictedContributionsCount
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
      commitContributionsByRepository(maxRepositories: 100) {
        repository { isPrivate }
        contributions { totalCount }
      }
      pullRequestContributionsByRepository(maxRepositories: 100) {
        repository { isPrivate }
        contributions { totalCount }
      }
    }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) { totalCount }
  }
}
"""

RECENT = 31  # 日別の棒に出す日数
NOTE = ["連続日数と", "日別の数は、", "プロフィールの草と", "同じく", "非公開分を含む"]


def graphql(query: str) -> dict:
    token = os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(f"GraphQL error: {data['errors']}")
    return data["data"]["user"]


def calendar_days(collection: dict) -> dict[date, int]:
    return {
        date.fromisoformat(d["date"]): d["contributionCount"]
        for w in collection["contributionCalendar"]["weeks"]
        for d in w["contributionDays"]
    }


def streaks(days: dict[date, int], today: date) -> tuple[list[date], list[date]]:
    """（いま続いている連続、最長の連続）を日付の並びで返す。

    今日がまだ 0 件でも、昨日まで続いていれば途切れたとは数えない。最長が複数あれば新しい方をとる。
    """
    current: list[date] = []
    longest: list[date] = []
    run: list[date] = []
    for d in sorted(d for d in days if d <= today):
        if days[d] > 0:
            run = run + [d] if run and d - run[-1] == timedelta(days=1) else [d]
            if len(run) >= len(longest):
                longest = run
    if run and today - run[-1] <= timedelta(days=1):
        current = run
    return current, longest


def fetch() -> dict:
    u = graphql(QUERY)
    cc = u["contributionsCollection"]
    recent = calendar_days(cc)
    today = max(recent)  # GitHub が返す最後の日を「今日」とする（実行環境の時差に左右されないように）
    # カレンダーは 1 回に 1 年分しか取れないので、最長の連続は年ごとに取ってつなぐ
    years = " ".join(
        f'y{y}: contributionsCollection(from: "{y}-01-01T00:00:00Z", to: "{y}-12-31T23:59:59Z") {{ {DAYS} }}'
        for y in cc["contributionYears"]
    )
    days: dict[date, int] = {}
    if years:
        for c in graphql(f"query($login: String!) {{ user(login: $login) {{ {years} }} }}").values():
            days.update(calendar_days(c))
    days.update(recent)
    current, longest = streaks(days, today)

    # 件数は非公開の活動を数えない（トークンの持ち主によって非公開分が含まれるため、公開分だけに絞る）
    def public(key: str) -> int:
        return sum(r["contributions"]["totalCount"] for r in cc[key] if not r["repository"]["isPrivate"])

    span = [today - timedelta(days=k) for k in reversed(range(RECENT))]
    return {
        "current": current,
        "longest": longest,
        "contributions": cc["contributionCalendar"]["totalContributions"] - cc["restrictedContributionsCount"],
        "commits": public("commitContributionsByRepository"),
        "pulls": public("pullRequestContributionsByRepository"),
        "repos": u["repositories"]["totalCount"],
        "recent": [(d, days.get(d, 0)) for d in span],
    }


def md(d: date) -> str:
    return f"{d.month}/{d.day}"


def period(run: list[date], today: date) -> str:
    """連続の期間。今年だけなら年を省く。"""
    if not run:
        return "—"
    a, b = run[0], run[-1]
    if a.year == b.year == today.year:
        return f"{md(a)}〜{md(b)}"
    return f"{a.year}/{md(a)}〜" + (md(b) if a.year == b.year else f"{b.year}/{md(b)}")


def render(tier: Tier, theme: Theme, d: dict) -> str:
    svg = Svg(tier, theme)
    W = tier.width
    size = tier.base
    big = 30 if tier.kind != "narrow" else 26
    today = d["recent"][-1][0]
    nums = [
        ("連続コントリビューション", period(d["current"], today), len(d["current"]), "日"),
        ("最長の連続", period(d["longest"], today), len(d["longest"]), "日"),
        ("コントリビューション", "過去1年・公開分", d["contributions"], ""),
        ("コミット", "過去1年・公開分", d["commits"], ""),
        ("プルリクエスト", "過去1年・公開分", d["pulls"], ""),
        ("公開リポジトリ", "フォークを除く", d["repos"], ""),
    ]
    y = 22.0
    if tier.kind == "narrow":
        for label, sub, v, unit in nums:
            svg.text(0, y + big * 0.8, label, color=theme.muted, weight=600)
            svg.text(0, y + big * 0.8 + 22, sub, color=theme.muted)
            if unit:
                svg.text(W, y + big * 0.85, unit, weight=600, anchor="end")
            svg.text(W - (size + 4 if unit else 0), y + big * 0.85, f"{v:,}", size=big, weight=700, anchor="end", mono=True)
            y += big + 42
            svg.hline(y - 13)
    else:
        cw = W / 3
        for k, (label, sub, v, unit) in enumerate(nums):
            if k == 3:
                y += big + 74
                svg.hline(y - 12)
                y += 6
            x = (k % 3) * cw
            if k % 3:
                svg.add(f'<rect x="{f(x - 12)}" y="{f(y)}" width="1" height="{f(big + 50)}" fill="{theme.line}"/>')
            svg.text(x, y + big * 0.85, f"{v:,}", size=big, weight=700, mono=True)
            if unit:
                svg.text(x + text_w(f"{v:,}", big, mono=True) + 4, y + big * 0.85, unit, weight=600)
            svg.text(x, y + big + 22, label, weight=600)
            svg.text(x, y + big + 46, sub, color=theme.muted)
        y += big + 62
        svg.hline(y)
    y += 18

    # 日別の棒。0 件の日は下の罫線だけを残す
    peak = max(v for _, v in d["recent"])
    svg.text(0, y + size, f"直近{RECENT}日", weight=600)
    svg.text(W, y + size, f"最多 {peak:,}件", color=theme.muted, anchor="end")
    y += size + 16
    bar_h = 64
    step = W / RECENT
    gap = 3 if tier.kind == "narrow" else 5
    for k, (_, v) in enumerate(d["recent"]):
        if v:
            h = max(bar_h * v / peak, 2)
            svg.add(f'<rect x="{f(k * step + gap / 2)}" y="{f(y + bar_h - h)}" width="{f(step - gap)}" height="{f(h)}" fill="{theme.fg}"/>')
    y += bar_h
    svg.hline(y)
    svg.text(0, y + size + 7, md(d["recent"][0][0]), color=theme.muted)
    svg.text(W, y + size + 7, md(today), color=theme.muted, anchor="end")
    y += size + 20
    for line in wrap(NOTE, size, W):
        svg.text(0, y + size, line, color=theme.muted)
        y += size + 8

    alt = (f"GitHub での活動（{today.year}/{md(today)} 時点）：連続コントリビューション {len(d['current'])}日、"
           f"最長の連続 {len(d['longest'])}日、過去1年のコントリビューション {d['contributions']:,}、"
           f"コミット {d['commits']:,}、プルリクエスト {d['pulls']:,}、公開リポジトリ {d['repos']}")
    return svg.render(y + 4, alt)


def main() -> None:
    d = fetch()
    OUT.mkdir(parents=True, exist_ok=True)
    for t in TIERS:
        for th in THEMES:
            (OUT / f"stats-{t.name}-{th.name}.svg").write_text(render(t, th, d), encoding="utf-8")
    check(["stats"])
    print(f"current={len(d['current'])} longest={len(d['longest'])} contributions={d['contributions']} "
          f"commits={d['commits']} pulls={d['pulls']} repos={d['repos']}")


if __name__ == "__main__":
    main()
