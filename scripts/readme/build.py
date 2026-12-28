"""プロフィール README の図（SVG）と README.md、README-text.md を生成する。

    python scripts/readme/build.py

- 見た目の方向性は 9me.dev（白黒・細い罫線・正方形グリッドのロゴ・眼鏡）にそろえる。内容は GitHub の入口として組む。
- リンク先は各作品の GitHub リポジトリ（非公開の Screact は大学の記事）。ポートフォリオへは冒頭の案内から誘導する。
- すべての図に「ライト・ダーク × 本文欄の幅 4 段階」の 8 枚を用意し、<picture> で 1 枚だけ出す。
- GitHub の活動の図（stats-*.svg）は stats.py が毎日作る。このスクリプトは消さない。
- SVG は手で直さず、このスクリプトを直してから書き出す。
"""

from __future__ import annotations

import base64
import random
import re
from html import escape, unescape

from common import (
    CARD_GUTTER,
    CARD_RATIO,
    EASE_OUT,
    OUT,
    REL,
    SRC,
    ROOT,
    THEMES,
    TIERS,
    Svg,
    Theme,
    Tier,
    check,
    f,
    picture_set,
    text_w,
    MONO,
    wrap,
)

# ---------------------------------------------------------------------------
# 掲載内容（作品の概要・受賞は 9me.dev の作品一覧と同じ文にする）
# ---------------------------------------------------------------------------

AFFILIATION = "金沢工業大学 情報工学科4年"
# 9me.dev のプロフィール「考え方」の一文
INTRO = ["既存のものは", "そのままに、", "新しい体験を", "加える", "ものづくりが", "好きです。"]

WORKS = [
    {
        "id": "screact",
        "title": "Screact",
        "href": "https://www.kanazawa-it.ac.jp/kitnews/2026/0902_hack.html",
        "prize": ["THE HACK 2026 ", "本戦 ", "大賞"],
        "summary": ["スマートフォンと", "PCだけで、", "普通の", "モニターや", "プロジェクターを", "指で", "操作できるように", "する", "システム。"],
        "thumb": "screact.jpg",
        "link_note": "大学の記事",
    },
    {
        "id": "recooplay",
        "title": "Re:Cooplay",
        "href": "https://github.com/jphacks/kz_2613",
        "prize": ["JPHACKS 2026 ", "審査委員特別賞・", "合同会社DMM.com賞"],
        "summary": ["一人用の", "PCゲームを", "改造せず、", "2〜4人で", "一つの", "キャラクターを", "分担操作できる", "システム。"],
        "thumb": "recooplay.jpg",
    },
    {
        "id": "4dx-home",
        "title": "4DX@HOME",
        "href": "https://github.com/jphacks/kz_2504",
        "prize": ["JPHACKS 2025 ", "審査委員特別賞・", "企業賞3社"],
        "summary": ["AIで", "映像を", "解析し、", "振動・光・風・水などの", "効果を", "映像に", "合わせて", "再生する", "家庭用4Dシステム。"],
        "thumb": "4dx-home.jpg",
    },
    {
        "id": "omoi",
        "title": "omoi",
        "href": "https://github.com/Ruaku1352/omoi",
        "prize": ["Tornado 2026 ", "NTTレゾナント", "テクノロジー賞"],
        "summary": ["写真と", "文章から", "人物や", "風景を", "切り出し、", "思い出を", "飾れる", "レイヤーアートに", "する", "システム。"],
        "thumb": "omoi.jpg",
    },
    {
        "id": "encounter",
        "title": "EnCounter",
        "href": "https://github.com/razy6174/EnCounter",
        "prize": ["スマプロハッカソン2026 ", "最優秀賞"],
        "summary": ["近くに", "いる人と", "気分・興味が", "合ったときに、", "振動で", "出会いを", "知らせる", "Androidアプリ。"],
        "thumb": "encounter.jpg",
    },
    {
        "id": "sleep-buster",
        "title": "Sleep Buster",
        "href": "https://github.com/Saisei2004/WILDCARD",
        "prize": ["Hackit 2025 ", "最優秀賞"],
        "summary": ["アラームで", "起きられない", "人を、", "離れた", "友人が", "ロボットを", "操作して", "起こす", "システム。"],
        "thumb": "sleep-buster.jpg",
    },
]

PROJECTS = [
    {
        "id": "utatane",
        "title": "Utatane",
        "href": "https://github.com/Soki0909/Utatane",
        "lang": "Rust",
        # 9me.dev の紹介文と同じ
        "summary": ["待っている", "AIエージェントを", "休眠させて", "メモリを", "空ける、", "Windows用の", "ターミナル。"],
    },
    {
        "id": "github-readme-svg",
        "title": "github-readme-svg",
        "href": "https://github.com/Soki0909/github-readme-svg",
        "lang": "JavaScript",
        # 9me.dev の紹介文と同じ
        "summary": ["GitHubの", "READMEに", "載せる", "図を", "SVGで", "作り、", "GitHubでの", "表示まで", "確かめる", "Agent Skill。"],
    },
    {
        "id": "mizuhiki-workbench",
        "title": "水引工房",
        "href": "https://github.com/Soki0909/mizuhiki-workbench",
        "lang": "JavaScript",
        # 9me.dev の紹介文と同じ
        "summary": ["水引を", "実際に", "結ぶ前に、", "結びの", "色を", "立体で", "確かめられる", "Webアプリ。"],
    },
    {
        "id": "shortcut-manager",
        "title": "Shortcut Manager",
        "href": "https://github.com/Soki0909/windows-shortcut-manager",
        "lang": "C#",
        "summary": ["Windowsの", "ショートカットキーに、", "アプリ・", "Webサイト・", "Chromeの", "タブグループを", "割り当てる。"],
    },
    {
        "id": "yokogawa-ai",
        "title": "横川AI",
        "href": "https://9me.dev/works/yokogawa-ai",
        "lang": "JavaScript",
        "summary": ["演劇の", "台詞・", "字幕・", "映像・", "効果音を、", "1つの", "操作で", "進める", "劇中システム。"],
    },
    {
        "id": "ticket-system",
        "title": "happy-chicken-ticket-system",
        "href": "https://github.com/Soki0909/happy-chicken-ticket-system",
        "lang": "JavaScript",
        "summary": ["工大祭の", "屋台で", "使った、", "QRコードの", "整理番号システム。"],
    },
    {
        "id": "portfolio",
        "title": "portfolio",
        "href": "https://github.com/Soki0909/portfolio",
        "lang": "TypeScript",
        "summary": ["作品と", "活動を、", "一覧と", "時系列で", "たどれる", "ポートフォリオサイト。"],
    },
    {
        "id": "pdf-to-markdown",
        "title": "pdf_to_markdown",
        "href": "https://github.com/Soki0909/pdf_to_markdown",
        "lang": "Python",
        "summary": ["PDFを", "Markdownに", "変換する", "CLIツール。"],
    },
    {
        "id": "quick-tab-mover",
        "title": "Quick Tab Mover",
        "href": "https://github.com/Soki0909/quick-tab-mover",
        "lang": "JavaScript",
        "summary": ["キーボードだけで", "Chromeの", "タブを", "移動・", "ジャンプする。"],
    },
]

SKILLS = [
    ("言語", ["Python", "TypeScript", "Kotlin", "Rust", "C#", "C / C++", "Java", "Dart"]),
    ("通信", ["WebSocket", "WebRTC", "BLE", "UDP", "MQTT", "REST API"]),
    ("アプリ・Web", ["React", "Astro", "Jetpack Compose", "Flutter", "Tauri", ".NET / WPF", "Chrome拡張"]),
    ("サーバー", ["FastAPI", "Node.js", "Firebase", "Cloud Run", "Cloudflare"]),
    ("AI・画像", ["MediaPipe", "OpenCV", "Gemini API", "EfficientSAM"]),
    ("ハードウェア", ["Raspberry Pi", "ESP32", "Arduino", "LEGO EV3"]),
]

# 節の見出し：（見出し, アイコン, 添える文）
HEADS = {
    "works": ("ハッカソン作品", "trophy", ["すべての作品で", "README・仕様書を", "執筆"]),
    "projects": ("個人開発", "box", None),
    "skills": ("技術スタック", "grid", None),
    "stats": ("GitHub での活動", "github", None),
}

# GitHub での活動の図が示すもの（数値は毎日変わるので、文には書かない）
STATS_ITEMS = "連続コントリビューション、過去1年のコントリビューション・コミット・プルリクエスト、公開リポジトリ、直近31日の日別の数"

# 外部リンクのアイコン（形は 9me.dev のアイコンと同じ）
PORTFOLIO = "https://9me.dev/home"
# 9me.dev の内容（作品・活動・これまでの歩み・記事・発表）
PORTFOLIO_NOTE = ["作品・活動・", "記事や発表を、", "一覧と時系列で", "まとめています。"]

SOCIAL = [
    ("zenn", "Zenn", "https://zenn.dev/9me",
     "M.264 23.771h4.984c.264 0 .498-.147.645-.352L19.614.874c.176-.293-.029-.645-.381-.645h-4.72c-.235 0-.44.117-.557.323L.03 23.361c-.088.176.029.41.234.41zM17.445 23.419l6.479-10.408c.205-.323-.029-.733-.41-.733h-4.691c-.176 0-.352.088-.44.235l-6.655 10.643c-.176.264.029.616.352.616h4.779c.234-.001.468-.118.586-.353z"),
    ("note", "note", "https://note.com/9me",
     "M0 .279c4.623 0 10.953-.235 15.498-.117 6.099.156 8.39 2.813 8.468 9.374.077 3.71 0 14.335 0 14.335h-6.598c0-9.296.04-10.83 0-13.759-.078-2.578-.814-3.807-2.795-4.041-2.097-.235-7.975-.04-7.975-.04v17.84H0Z"),
    ("mathlog", "Mathlog", "https://mathlog.info/users/raIAdq0dpjYVwcKxGPieX40gx5n1",
     "M21.83 19.16C20.99 20.28 19.96 21.26 18.79 22.02C16.9 23.27 14.63 24 12.2 24C9.46 24 6.95 23.09 4.93 21.55C3.85 20.73 2.92 19.74 2.17 18.61C3.36 17.79 4.32 16.67 4.93 15.35C5.4 14.33 5.67 13.19 5.67 12C5.67 10.8 5.4 9.67 4.93 8.65C4.32 7.33 3.36 6.21 2.17 5.39C2.92 4.26 3.85 3.26 4.93 2.45C6.95 0.91 9.46 0 12.2 0C14.63 0 16.9 0.73 18.79 1.98C19.96 2.75 20.99 3.72 21.83 4.84C20.61 5.45 19.56 6.36 18.8 7.48C18.03 6.36 16.98 5.45 15.76 4.84C14.69 4.3 13.48 4 12.19 4C10.52 4 8.96 4.51 7.68 5.39C8.94 7.28 9.66 9.56 9.66 12C9.66 14.44 8.93 16.72 7.68 18.61C8.96 19.49 10.52 20 12.19 20C13.48 20 14.69 19.7 15.76 19.16C16.98 18.55 18.03 17.64 18.8 16.52C19.56 17.64 20.61 18.55 21.83 19.16Z"),
    ("x", "X", "https://x.com/9meeeeee",
     "M14.234 10.162 22.977 0h-2.072l-7.591 8.824L7.251 0H.258l9.168 13.343L.258 24H2.33l8.016-9.318L16.749 24h6.993zm-2.837 3.299-.929-1.329L3.076 1.56h3.182l5.965 8.532.929 1.329 7.754 11.09h-3.182z"),
]
ICON_SIZE = 22

# ---------------------------------------------------------------------------
# 部品の形（9me.dev の部品と同じ形）
# ---------------------------------------------------------------------------

LOGO_VIEWBOX = (-0.3, -4.3, 49.1, 14.6)
LOGO = [
    (0.0, ["M0 -4h2.6v14h-2.6z", "M1.3 8.337L8.845 0L5.339 0L1.3 4.463z", "M2.666 4.89L5.679 10L8.817 10L4.567 2.79z"]),
    (9.9, ["M0 0h2.6v7.4h-2.6z", "M2.6 7.4L0 7.4A2.6 2.6 0 0 0 2.6 10z", "M2.6 7.4h4.8v2.6h-4.8z", "M7.4 0h2.6v10h-2.6z"]),
    (21.2, ["M0 0h2.6v10h-2.6z", "M2.6 0h4.1v2.6h-4.1z", "M6.7 2.6L9.3 2.6A2.6 2.6 0 0 0 6.7 0z", "M6.7 2.6h2.6v7.4h-2.6z",
            "M9.3 0h4.1v2.6h-4.1z", "M13.4 2.6L16 2.6A2.6 2.6 0 0 0 13.4 0z", "M13.4 2.6h2.6v7.4h-2.6z"]),
    (38.5, ["M2.6 2.6L2.6 0A2.6 2.6 0 0 0 0 2.6z", "M2.6 0h4.8v2.6h-4.8z", "M7.4 2.6L10 2.6A2.6 2.6 0 0 0 7.4 0z",
            "M7.4 2.6h2.6v3.605h-2.6z", "M2.6 3.995h4.8v2.21h-4.8z", "M0 2.6h2.6v4.8h-2.6z",
            "M2.6 7.4L0 7.4A2.6 2.6 0 0 0 2.6 10z", "M2.6 7.4h7.01v2.6h-7.01z"]),
]

TROPHY = ["M4 2h12v3H4z", "M1 5h3v3A3 3 0 0 1 1 5z", "M16 5h3A3 3 0 0 1 16 8z", "M5 5h10v4H5z",
          "M5 9h5v5A5 5 0 0 1 5 9z", "M10 9h5a5 5 0 0 1-5 5z", "M9 14h2v2H9z", "M6 16h8v2H6z"]

GITHUB_MARK = ("M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04"
               "-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 "
               "1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31"
               ".465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 "
               "3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 "
               "5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627"
               "-5.373-12-12-12")


def glasses_parts() -> tuple[tuple[float, float, float, float], list[tuple[str, str]]]:
    raw = (SRC / "glasses.svg").read_text(encoding="utf-8")
    vb = tuple(float(v) for v in re.search(r'viewBox="([^"]+)"', raw).group(1).split())
    return vb, re.findall(r'<path data-part="([a-z-]+)" d="([^"]+)"', raw)


def trophy(svg: Svg, x: float, y: float, size: float, color: str | None = None) -> None:
    color = color or svg.c.fg
    paths = "".join(f'<path d="{d}"/>' for d in TROPHY)
    svg.add(f'<g transform="translate({f(x)} {f(y)}) scale({f(size / 20)})" fill="{color}" stroke="{color}" stroke-width="0.08">{paths}</g>')


def doc_icon(svg: Svg, x: float, y: float, size: float) -> None:
    s = size / 20
    c = svg.c.fg
    svg.add(f'<g transform="translate({f(x)} {f(y)}) scale({f(s)})"><rect x="4" y="1.5" width="12" height="17" fill="none" '
            f'stroke="{c}" stroke-width="2"/><path d="M7 6.5h6M7 10h6M7 13.5h4" stroke="{c}" stroke-width="1.6"/></g>')


def logo_group(theme: Theme, x: float, y: float, s: float, animate: list[str] | None = None) -> str:
    """ロゴ。animate にリストを渡すと、部品が散らばった所から組み上がる CSS をそこへ足す。"""
    vx, vy, _, _ = LOGO_VIEWBOX
    rnd = random.Random(7)
    groups = []
    i = 0
    for lx, ds in LOGO:
        inner = []
        for d in ds:
            if animate is not None:
                dx, dy = rnd.uniform(-14, 14), rnd.uniform(-10, 10)
                rot = rnd.choice([-90, -45, 45, 90, 180])
                animate.append(
                    f"@keyframes p{i} {{ from {{ transform: translate({f(dx)}px, {f(dy)}px) rotate({rot}deg); opacity: 0; }} }}"
                    f" .p{i} {{ animation: p{i} 1.1s {EASE_OUT} {f(0.15 + i * 0.045)}s both; }}"
                )
                inner.append(f'<path class="pc p{i}" d="{d}"/>')
            else:
                inner.append(f'<path d="{d}"/>')
            i += 1
        if animate is not None:
            # 組み上がったあと、文字が順に小さく跳ねる（7 秒ごと）
            j = len(groups)
            animate.append(f".h{j} {{ animation: hop 7s ease-in-out {f(2.6 + j * 0.13)}s infinite; }}")
            groups.append(f'<g transform="translate({f(lx)} 0)"><g class="h{j}">{"".join(inner)}</g></g>')
        else:
            groups.append(f'<g transform="translate({f(lx)} 0)">{"".join(inner)}</g>')
    if animate is not None:
        animate.append(".pc { transform-box: fill-box; transform-origin: center; }")
        animate.append("@keyframes hop { 0%, 9%, 100% { transform: none; } 4% { transform: translateY(-1.3px); } }")
    return (f'<g transform="translate({f(x - vx * s)} {f(y - vy * s)}) scale({f(s)})" fill="{theme.fg}" stroke="{theme.fg}" '
            f'stroke-width="0.14" stroke-linejoin="round">{"".join(groups)}</g>')


# ---------------------------------------------------------------------------
# 図 1：冒頭（ロゴ・所属・ひとこと・眼鏡）
# ---------------------------------------------------------------------------


def hero(tier: Tier, theme: Theme) -> tuple[str, float]:
    svg = Svg(tier, theme)
    W = tier.width
    if tier.kind == "wide":
        logo_s, aff_size, aff_y, intro_y = 6.2, 21, 150, 182
        g_w, g_x, g_y = 210, W - 230, 14
        limit = W
    elif tier.kind == "mid":
        logo_s, aff_size, aff_y, intro_y = 5.2, 20, 132, 162
        g_w, g_x, g_y = 160, W - 172, 16
        limit = W
    else:
        logo_s, aff_size, aff_y, intro_y = 4.4, 18, 118, 146
        g_w, g_x, g_y = 98, W - 100, 18
        if W < 340:  # xs：ロゴと眼鏡が重ならないよう、どちらも少し小さくする
            logo_s, aff_y, intro_y = 3.9, 110, 138
            g_w, g_x, g_y = 80, W - 82, 22
        limit = W
    svg.add(logo_group(theme, 0, 18, logo_s, animate=svg.css))
    svg.text(0, aff_y, AFFILIATION, size=aff_size, weight=600)

    # ひとこと：1 文字ずつ打ち出し、打ち終わったら文末でカーソルが点滅する（それまでカーソルは隠す）。
    # 文字は最初から場所を取っているので（opacity）、動きを止めたときは全文がそのまま見える
    size = tier.base + 1
    lines = wrap(INTRO, size, limit - 24)
    t, per = 1.6, 0.06
    svg.css.append("@keyframes chin { from { opacity: 0; } to { opacity: 1; } } .ch { animation: chin 0.04s linear both; }"
                   " @keyframes curin { from { opacity: 0; } }"
                   " @keyframes blink { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }")
    for k, line in enumerate(lines):
        spans = []
        for ch in line:
            spans.append(f'<tspan class="ch" style="animation-delay:{f(t)}s">{escape(ch)}</tspan>')
            t += per
        if k == len(lines) - 1:
            svg.css.append(f".cur {{ animation: curin 0.04s linear {f(t)}s both, blink 1.1s step-end {f(t)}s infinite; }}")
            spans.append(f'<tspan class="cur" dx="2" fill="{theme.fg}">▍</tspan>')
        svg.add(f'<text x="0" y="{f(intro_y + k * 26)}" font-size="{f(size)}">{"".join(spans)}</text>')

    # 眼鏡：ブリッジから外側へ組み上がり、そのあとはゆっくり浮き沈みして、ときどき光が横切る
    (gx0, gy0, gw, gh), parts = glasses_parts()
    gs = g_w / gw
    order = {"bridge": 0, "lens-left": 1, "lens-right": 1, "temple-top": 2, "plug": 3}
    gp = []
    for name, d in parts:
        svg.css.append(
            f"@keyframes g-{name} {{ from {{ opacity: 0; transform: translateY(-14px) scale(0.96); }} }}"
            f" .g-{name} {{ transform-box: fill-box; transform-origin: center; animation: g-{name} 0.9s {EASE_OUT} "
            f"{f(1.0 + order.get(name, 2) * 0.16)}s both; }}"
        )
        gp.append(f'<path class="g-{name}" d="{d}"/>')
    svg.defs.append('<clipPath id="gl">' + "".join(f'<path clip-rule="evenodd" d="{d}"/>' for _, d in parts) + "</clipPath>")
    band = gw * 0.16
    svg.css.append(
        f"@keyframes float {{ 0%, 100% {{ transform: translateY(0); }} 50% {{ transform: translateY({f(-5 / gs)}px); }} }}"
        f" .float {{ animation: float 4.5s ease-in-out 2.2s infinite; }}"
        f" @keyframes shine {{ 0% {{ transform: translateX(0); }} 22%, 100% {{ transform: translateX({f(gw + band * 2)}px); }} }}"
        f" .shine {{ animation: shine 5.5s ease-in-out 2.6s infinite; }}"
    )
    shine = (f'<g clip-path="url(#gl)"><g transform="skewX(-20)"><rect class="shine" x="{f(gx0 - band * 1.2 + gh * 0.4)}" y="{f(gy0 - gh)}" '
             f'width="{f(band)}" height="{f(gh * 3)}" fill="{theme.bg}" opacity="0.7"/></g></g>')
    svg.add(f'<g transform="translate({f(g_x - gx0 * gs)} {f(g_y - gy0 * gs)}) scale({f(gs)})"><g class="float">'
            f'<g fill="{theme.fg}" fill-rule="evenodd">{"".join(gp)}</g>{shine}</g></g>')

    h = intro_y + 26 * (len(lines) - 1) + 10
    return svg.render(h, f"kume — {AFFILIATION}。{''.join(INTRO)}"), h


# ---------------------------------------------------------------------------
# 図 2：ポートフォリオへの案内
# ---------------------------------------------------------------------------


def banner(tier: Tier, theme: Theme) -> tuple[str, float]:
    svg = Svg(tier, theme)
    W = tier.width
    size = tier.base
    pad = 18 if tier.kind != "narrow" else 14
    (gx0, gy0, gw, gh), parts = glasses_parts()
    # 狭い幅では眼鏡を省き、文の幅を確保する
    g_w = 64 if tier.kind != "narrow" else 0
    gs = g_w / gw
    tx = pad + g_w + 18 if g_w else pad + 4
    btn = 44 if tier.kind != "narrow" else 36
    note = wrap(PORTFOLIO_NOTE, size, W - tx - btn - pad * 2)
    title = tier.title + 2
    h = max(pad * 2 + title + 10 + 24 * len(note), btn + pad * 2)
    svg.add(f'<rect x="0.75" y="0.75" width="{f(W - 1.5)}" height="{f(h - 1.5)}" fill="none" stroke="{theme.fg}" stroke-width="1.5"/>')
    # 眼鏡はときどきまばたきするように縦に縮む
    svg.css.append("@keyframes wink { 0%, 92%, 100% { transform: scaleY(1); } 95% { transform: scaleY(0.25); } }"
                   " .wink { transform-box: fill-box; transform-origin: center; animation: wink 6s ease-in-out 1.5s infinite; }")
    if g_w:
        svg.add(f'<g transform="translate({f(pad - gx0 * gs)} {f((h - gh * gs) / 2 - gy0 * gs)}) scale({f(gs)})">'
                f'<g class="wink" fill="{theme.fg}" fill-rule="evenodd">' + "".join(f'<path d="{d}"/>' for _, d in parts) + "</g></g>")
    ty = (h - (title + 10 + 24 * len(note))) / 2 + title
    svg.add(f'<text x="{f(tx)}" y="{f(ty)}" font-size="{f(title)}" font-weight="700">ポートフォリオ'
            f'<tspan dx="10" font-size="{f(size)}" font-weight="400" fill="{theme.muted}" font-family=\'{MONO}\'>9me.dev</tspan></text>')
    for k, line in enumerate(note):
        svg.text(tx, ty + 10 + 24 * (k + 1) - 4, line, color=theme.muted)
    # 右端の矢印のボタン：矢印が右へ小さく動き続ける
    bx, by = W - pad - btn, (h - btn) / 2
    svg.add(f'<rect x="{f(bx)}" y="{f(by)}" width="{btn}" height="{btn}" fill="{theme.fg}"/>')
    svg.css.append("@keyframes nudge { 0%, 100% { transform: translateX(-3px); } 50% { transform: translateX(3px); } }"
                   " .nudge { animation: nudge 1.6s ease-in-out infinite; }")
    c = btn / 2
    svg.add(f'<g transform="translate({f(bx + c)} {f(by + c)})"><g class="nudge"><path d="M-9 0h16M1 -7l7 7l-7 7" fill="none" '
            f'stroke="{theme.bg}" stroke-width="2.4" stroke-linecap="square"/></g></g>')
    return svg.render(h + 2, "ポートフォリオ 9me.dev：" + "".join(PORTFOLIO_NOTE)), h + 2


# ---------------------------------------------------------------------------
# 図 3：外部リンクのアイコン（1 つずつリンクにするので 1 枚ずつ）
# ---------------------------------------------------------------------------


def icon_width(path: str | None) -> int:
    return ICON_SIZE * 3 // 2 if path is None else ICON_SIZE


def icon(theme: Theme, path: str | None) -> str:
    s = ICON_SIZE
    w = icon_width(path)
    if path is None:  # ポートフォリオは眼鏡のアイコン（横長なので幅を広く取る）
        (gx0, gy0, gw, gh), parts = glasses_parts()
        k = w / gw
        oy = (s - gh * k) / 2
        body = (f'<g transform="translate({f(-gx0 * k)} {f(oy - gy0 * k)}) scale({f(k)})" fill-rule="evenodd">'
                + "".join(f'<path d="{d}"/>' for _, d in parts) + "</g>")
    else:
        body = f'<g transform="scale({f(s / 24)})"><path d="{path}"/></g>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{s}" viewBox="0 0 {w} {s}" fill="{theme.fg}">{body}</svg>\n'


# ---------------------------------------------------------------------------
# 図 4：節の見出し
# ---------------------------------------------------------------------------


def head_icon(svg: Svg, kind: str, x: float, y: float, s: float) -> None:
    c = svg.c.fg
    if kind == "trophy":
        trophy(svg, x, y, s)
    elif kind == "doc":
        doc_icon(svg, x, y, s)
    elif kind == "box":
        svg.add(f'<g transform="translate({f(x)} {f(y)}) scale({f(s / 20)})"><rect x="2" y="4" width="16" height="12" fill="none" '
                f'stroke="{c}" stroke-width="2"/><path d="M10 4v12" stroke="{c}" stroke-width="2"/></g>')
    elif kind == "grid":
        svg.add(f'<g transform="translate({f(x)} {f(y)}) scale({f(s / 20)})" fill="{c}"><rect x="2" y="2" width="7" height="7"/>'
                f'<rect x="11" y="2" width="7" height="7"/><rect x="2" y="11" width="7" height="7"/>'
                f'<rect x="11.5" y="11.5" width="6" height="6" fill="none" stroke="{c}" stroke-width="1.5"/></g>')
    elif kind == "github":
        svg.add(f'<g transform="translate({f(x)} {f(y)}) scale({f(s / 24)})" fill="{c}"><path d="{GITHUB_MARK}"/></g>')


def heading(tier: Tier, theme: Theme, title: str, icon_kind: str, note: list[str] | None) -> tuple[str, float]:
    """節の見出し。README では h2 の中に置く。下の罫線は GitHub が h2 に付けるので、図には描かない。"""
    svg = Svg(tier, theme)
    size = tier.heading
    base = 36 + size
    head_icon(svg, icon_kind, 0, base - size * 0.5 - 10, 20)
    svg.text(30, base, title, size=size, weight=700)
    bottom = base + 8
    alt = title
    if note:
        text = "".join(note)
        alt += f"（{text}）"
        if tier.kind == "narrow":
            # 狭い幅では見出しの下に置く
            lines = wrap(note, tier.base, tier.width)
            for k, line in enumerate(lines):
                svg.text(0, base + 29 + k * 24, line, color=theme.muted)
            h = base + 29 + 24 * (len(lines) - 1) + 8
            return svg.render(h, alt), h
        svg.text(tier.width, base - 2, text, color=theme.muted, anchor="end")
    return svg.render(bottom, alt), bottom


# ---------------------------------------------------------------------------
# 図 5：ハッカソン作品の行
# ---------------------------------------------------------------------------

GAP = 16  # カードの下の空き（行と行の間）
PAD = 18


ROW_GUTTER = 32  # 罫線で区切る行の、列の間の空き

# 作品は PC の幅（wide）だけ 2 列、それ以外は 1 列
WORK_COLUMNS = {"narrow": 1, "mid": 1, "wide": 2}


def card_width(tier: Tier, ncol: int | None = None) -> float:
    ncol = tier.columns if ncol is None else ncol
    return tier.width * CARD_RATIO if ncol == 2 else tier.width


def card_frame(tier: Tier, col: int, ncol: int | None = None, gutter: float = CARD_GUTTER) -> tuple[float, float]:
    """(画像の幅, カードの中身の幅)。2 列のときは列の間の空きの半分ずつを、内側に空ける。"""
    ncol = tier.columns if ncol is None else ncol
    full = card_width(tier, ncol)
    return full, (full - gutter / 2 if ncol == 2 else full)


def shift(svg: Svg, tier: Tier, col: int, ncol: int | None = None, gutter: float = CARD_GUTTER) -> None:
    """右の列のカードは、空きの半分だけ右へずらす。"""
    ncol = tier.columns if ncol is None else ncol
    if ncol == 2 and col == 1:
        svg.body = [f'<g transform="translate({f(gutter / 2)} 0)">'] + svg.body + ["</g>"]


def tags(svg: Svg, x0: float, y: float, limit: float, items: list[str]) -> float:
    """枠線だけの札を並べ、最後の行の下端を返す。"""
    size = svg.t.base
    th = size + 12
    x = x0
    for it in items:
        tw = text_w(it, size) + 16
        if x > x0 and x + tw > x0 + limit:
            x = x0
            y += th + 6
        svg.add(f'<rect x="{f(x + 0.5)}" y="{f(y + 0.5)}" width="{f(tw - 1)}" height="{f(th - 1)}" fill="none" stroke="{svg.c.line}"/>')
        svg.text(x + tw / 2, y + th / 2 + size * 0.36, it, color=svg.c.muted, anchor="middle")
        x += tw + 6
    return y + th


THUMB_W = {"narrow": 72, "mid": 144, "wide": 128}


def work_card(tier: Tier, theme: Theme, w: dict, height: float | None = None, col: int = 0) -> tuple[str, float]:
    """9me.dev の作品一覧の行と同じ組み方：左に小さなサムネイル、右に名前・概要・受賞。行の下に罫線。"""
    ncol = WORK_COLUMNS[tier.kind]
    full, cw = card_frame(tier, col, ncol, ROW_GUTTER)
    svg = Svg(tier, theme, width=full)
    size = tier.base
    lh = size * 1.6
    top = 20

    tw = THUMB_W[tier.kind]
    th = tw * 9 / 16
    img = base64.b64encode((SRC / w["thumb"]).read_bytes()).decode()
    svg.add(f'<image x="0" y="{top}" width="{tw}" height="{f(th)}" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{img}"/>')
    svg.add(f'<rect x="0.5" y="{top + 0.5}" width="{tw - 1}" height="{f(th - 1)}" fill="none" stroke="{theme.line}"/>')

    x = tw + (12 if tier.kind == "narrow" else 18)
    inner = cw - x
    y = top + tier.title * 0.82
    svg.add(f'<text x="{f(x)}" y="{f(y)}" font-size="{f(tier.title)}" font-weight="700">{escape(w["title"])}'
            f'<tspan dx="6" font-weight="400" fill="{theme.muted}">↗</tspan></text>')
    y += lh + 2

    for line in wrap(w["summary"], size, inner):
        svg.text(x, y, line)
        y += lh
    y += 2

    # 受賞
    trophy(svg, x, y - size * 0.86, size)
    for line in wrap(w["prize"], size, inner - 24):
        svg.text(x + 24, y, line)
        y += lh

    bottom = max(top + th, y - lh + size * 0.45) + 20
    h = max(bottom, height or 0)
    svg.hline(h - 1, 0, cw)
    shift(svg, tier, col, ncol, ROW_GUTTER)
    alt = f"{w['title']}：{''.join(w['summary'])} {''.join(w['prize'])}"
    return svg.render(h, alt), h


# ---------------------------------------------------------------------------
# 図 6：個人開発の行（作品と同じく罫線で区切る。サムネイルはなし）
# ---------------------------------------------------------------------------


def project_card(tier: Tier, theme: Theme, p: dict, height: float | None = None, col: int = 0,
                 ncol: int | None = None) -> tuple[str, float]:
    full, cw = card_frame(tier, col, ncol, ROW_GUTTER)
    svg = Svg(tier, theme, width=full)
    size = tier.base
    lh = size * 1.6
    y = 18 + size + 2
    lang_w = text_w(p["lang"], size) + 16
    title_lines = wrap(re.findall(r"[^_\-]+[_\-]?", p["title"]) or [p["title"]], size + 1, cw - lang_w - 8, bold=True)
    for k, line in enumerate(title_lines):
        svg.text(0, y + k * lh, line, size=size + 1, weight=700)
    svg.add(f"<text x=\"{f(cw)}\" y=\"{f(y)}\" font-size=\"{f(size)}\" fill=\"{theme.muted}\" text-anchor=\"end\" font-family='{MONO}'>{escape(p['lang'])}</text>")
    y += lh * len(title_lines) + 2
    for line in wrap(p["summary"], size, cw):
        svg.text(0, y, line, color=theme.muted)
        y += lh
    bottom = y - lh + size * 0.45 + 18
    h = max(bottom, height or 0)
    svg.hline(h - 1, 0, cw)
    shift(svg, tier, col, ncol, ROW_GUTTER)
    return svg.render(h, f"{p['title']}（{p['lang']}）：{''.join(p['summary'])}"), h


# ---------------------------------------------------------------------------
# 図 7：技術スタック
# ---------------------------------------------------------------------------


def skills(tier: Tier, theme: Theme) -> tuple[str, float]:
    svg = Svg(tier, theme)
    W = tier.width
    size = tier.base
    tag_h = size + 14
    y = 8
    stacked = tier.kind == "narrow"
    col = 0 if stacked else (130 if tier.kind == "wide" else 118)
    for k, (cat, items) in enumerate(SKILLS):
        if stacked:
            svg.text(0, y + size, cat, color=theme.muted, weight=600)
            y += size + 12
        else:
            svg.text(0, y + tag_h / 2 + size * 0.36, cat, color=theme.muted, weight=600)
        x0 = col
        x = x0
        row_y = y
        for it in items:
            tw = text_w(it, size) + 18
            if x > x0 and x + tw > W:
                x = x0
                row_y += tag_h + 6
            svg.add(f'<rect x="{f(x + 0.5)}" y="{f(row_y + 0.5)}" width="{f(tw - 1)}" height="{f(tag_h - 1)}" fill="none" stroke="{theme.line}"/>')
            svg.text(x + tw / 2, row_y + tag_h / 2 + size * 0.36, it, anchor="middle")
            x += tw + 6
        y = row_y + tag_h + 14
        if k < len(SKILLS) - 1:
            svg.hline(y - 0.5)
            y += 14
    alt = "技術スタック：" + " ／ ".join(f"{c}：{'、'.join(i)}" for c, i in SKILLS)
    return svg.render(y + 2, alt), y + 2


# ---------------------------------------------------------------------------
# README の組み立て
# ---------------------------------------------------------------------------


def head_tag(level: int, name: str, title: str, alt: str) -> str:
    """図の見出しを、本物の見出しタグに入れる。

    GitHub の目次は alt を見ないので、図だけの見出しは名前が空になる。画面にも読み上げにも出ない <rp> に
    同じ見出しの文字を入れて、目次の名前にする。読み上げは図の alt が受け持つ。
    """
    return f"<h{level}><rp>{escape(title)}</rp>{picture_set(name, alt, align='absbottom')}</h{level}>"


def text_readme() -> str:
    """README-text.md。README.md と同じ内容を、画像なしの Markdown で同じデータから書く。

    GitHub の活動は毎日変わるので数値を書かず、図が示すものと見られる場所を書く（毎日の更新は図だけでよい）。
    """
    out = [
        "<!-- このファイルは scripts/readme/build.py が生成する。直接編集しない。 -->",
        "",
        "# kume",
        "",
        AFFILIATION,
        "",
        "".join(INTRO),
        "",
        "リンク：" + " / ".join(f"[{label}]({url})" for _, label, url, _ in SOCIAL),
        "",
        f"**[ポートフォリオ 9me.dev]({PORTFOLIO})**：{''.join(PORTFOLIO_NOTE)}",
        "",
        f"## {HEADS['works'][0]}",
        "",
        "".join(HEADS["works"][2]),
        "",
        *(f"- **[{w['title']}]({w['href']})**：{''.join(w['summary'])}（受賞：{''.join(w['prize'])}）" for w in WORKS),
        "",
        f"## {HEADS['projects'][0]}",
        "",
        *(f"- **[{p['title'].replace('_', chr(92) + '_')}]({p['href']})**（{p['lang']}）：{''.join(p['summary'])}" for p in PROJECTS),
        "",
        f"## {HEADS['skills'][0]}",
        "",
        *(f"- {c}：{'、'.join(i)}" for c, i in SKILLS),
        "",
        f"## {HEADS['stats'][0]}",
        "",
        f"[README.md](README.md) の図に、{STATS_ITEMS}を載せています。図は毎日更新されます。"
        "日ごとの活動は[プロフィール](https://github.com/Soki0909)の草でも見られます。",
        "",
    ]
    return "\n".join(out)


def build() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.svg"):
        if not old.name.startswith("stats-"):
            old.unlink()
    (OUT / "hide.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0"/>\n', encoding="utf-8")

    alts: dict[str, str] = {}

    def write(name: str, t: Tier, th: Theme, svg: str) -> None:
        (OUT / f"{name}-{t.name}-{th.name}.svg").write_text(svg, encoding="utf-8")
        alts[name] = unescape(re.search(r'aria-label="([^"]*)"', svg).group(1))

    def emit(name: str, fn, *args) -> None:
        for t in TIERS:
            for th in THEMES:
                write(name, t, th, fn(t, th, *args)[0])

    def emit_cards(prefix: str, fn, items: list[dict], cols: dict[str, int] | None = None) -> None:
        """2 列の版では、同じ行の 2 枚の高さをそろえる。"""
        for t in TIERS:
            n = cols[t.kind] if cols else t.columns
            for th in THEMES:
                for i in range(0, len(items), n):
                    row = items[i:i + n]
                    hmax = max(fn(t, th, it, None, c)[1] for c, it in enumerate(row))
                    for c, it in enumerate(row):
                        write(f"{prefix}-{it['id']}", t, th, fn(t, th, it, hmax, c)[0])

    for slug, _, _, path in SOCIAL:
        for th in THEMES:
            (OUT / f"icon-{slug}-{th.name}.svg").write_text(icon(th, path), encoding="utf-8")

    emit("hero", hero)
    emit("portfolio", banner)
    for key, args in HEADS.items():
        emit(f"head-{key}", heading, *args)
    emit_cards("work", work_card, WORKS, WORK_COLUMNS)
    emit_cards("project", project_card, PROJECTS[:len(PROJECTS) - len(PROJECTS) % 2])
    if len(PROJECTS) % 2:  # 最後に 1 つ余るときは、2 列の版でも幅いっぱいの 1 行にする（右半分が欠けて見えないように）
        last = PROJECTS[-1]
        emit(f"project-{last['id']}", project_card, last, None, 0, 1)
    emit("skills", skills)
    check()

    half = {"narrow": "100%", "mid": f"{CARD_RATIO * 100:g}%", "wide": f"{CARD_RATIO * 100:g}%"}

    def card(name: str, href: str, widths: dict[str, str] = half) -> str:
        return f'<a href="{href}">{picture_set(name, alts[name], widths)}</a>'

    work_w = {k: ("100%" if n == 1 else half[k]) for k, n in WORK_COLUMNS.items()}

    def project_w(k: int) -> dict[str, str]:
        alone = len(PROJECTS) % 2 and k == len(PROJECTS) - 1
        return {kind: "100%" for kind in half} if alone else half

    icons = "&nbsp;&nbsp;&nbsp;".join(
        f'<a href="{url}"><picture><source media="(prefers-color-scheme: dark)" srcset="{REL}/icon-{slug}-dark.svg">'
        f'<img src="{REL}/icon-{slug}-light.svg" width="{icon_width(path)}" height="{ICON_SIZE}" alt="{escape(label)}"></picture></a>'
        for slug, label, url, path in SOCIAL
    )
    stats_alt = f"GitHub での活動（{STATS_ITEMS}）"

    def head(key: str) -> str:
        return head_tag(2, f"head-{key}", HEADS[key][0], alts[f"head-{key}"])

    parts = [
        "<!-- このファイルは scripts/readme/build.py が生成する。直接編集しない。 -->",
        "",
        head_tag(1, "hero", "kume", alts["hero"]),
        "",
        f'<p>{icons}</p>',
        "",
        f'<p><a href="{PORTFOLIO}">{picture_set("portfolio", alts["portfolio"])}</a></p>',
        "",
        head("works"),
        "",
        "<p>" + "".join(card(f"work-{w['id']}", w["href"], work_w) for w in WORKS) + "</p>",
        "",
        head("projects"),
        "",
        "<p>" + "".join(card(f"project-{p['id']}", p["href"], project_w(k)) for k, p in enumerate(PROJECTS)) + "</p>",
        "",
        head("skills"),
        "",
        f"<p>{picture_set('skills', alts['skills'])}</p>",
        "",
        head("stats"),
        "",
        f"<p>{picture_set('stats', stats_alt)}</p>",
        "",
    ]
    (ROOT / "README.md").write_text("\n".join(parts), encoding="utf-8")
    (ROOT / "README-text.md").write_text(text_readme(), encoding="utf-8")
    print(f"wrote {len(list(OUT.glob('*.svg')))} svg files, README.md and README-text.md")


if __name__ == "__main__":
    build()
