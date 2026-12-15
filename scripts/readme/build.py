"""プロフィール README の図（SVG）と README.md を生成する。

    python scripts/readme/build.py

- 見た目は 9me.dev（白黒・細い罫線・正方形グリッドのロゴ・相棒）に合わせる。
- すべての図に「ライト・ダーク × 本文欄の幅 3 段階」の 6 枚を用意し、<picture> で 1 枚だけ出す。
- SVG は手で直さず、このスクリプトを直してから書き出す。
"""

from __future__ import annotations

import base64
import random
import re
from dataclasses import dataclass
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = Path(__file__).resolve().parent / "src"
OUT = ROOT / "assets" / "readme"
REL = "assets/readme"

SITE = "https://9me.dev"

# ---------------------------------------------------------------------------
# 版（本文欄の幅で区切る）
#
# プロフィール画面の README 欄の幅は、画面の幅（スクロールバー込み）に対して次のとおり（2026-12-15 に Chrome で実測）。
#   〜767px : 画面幅 − 97     768〜1011px : 画面幅 − 385     1012px〜 : 画面幅 − 449（上限 846）
# 本文欄 500px 未満を narrow、500〜719px を mid、720px 以上を wide とし、画面の幅に直したのが下の条件。
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Tier:
    name: str
    width: int
    hide_media: str  # この版を使わない画面の幅
    base: float  # 本文の文字（表示時に 12.5px 以上になる大きさ）
    title: float
    heading: float


TIERS = [
    Tier("narrow", 340, "(min-width: 597px) and (max-width: 767px), (min-width: 885px)", 15.5, 18, 20),
    Tier("mid", 620, "(max-width: 596px), (min-width: 768px) and (max-width: 884px), (min-width: 1169px)", 15.6, 19, 21),
    Tier("wide", 846, "(max-width: 1168px)", 15, 20, 22),
]


# 各版がいちばん縮むときの本文欄の幅（narrow は幅 360px のスマホでスクロールバーなし：360 − 81）
MIN_COLUMN = {"narrow": 279, "mid": 500, "wide": 720}
MIN_TEXT = 12.5


@dataclass(frozen=True)
class Theme:
    name: str
    fg: str
    muted: str
    line: str
    bg: str  # 目など、背景色で抜く所に使う


THEMES = [
    Theme("light", "#0c0c0c", "#5f5f5f", "#e1e1e1", "#ffffff"),
    Theme("dark", "#ececec", "#9198a1", "#30363d", "#0d1117"),
]

SANS = (
    '-apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, '
    '"Hiragino Sans", "Hiragino Kaku Gothic ProN", "Yu Gothic UI", "Yu Gothic", Meiryo, '
    '"Noto Sans JP", sans-serif'
)
MONO = 'ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace'

EASE_OUT = "cubic-bezier(0.22, 1, 0.36, 1)"

# ---------------------------------------------------------------------------
# 掲載内容（9me.dev の掲載内容に合わせる。事実を足さない）
# ---------------------------------------------------------------------------

AFFILIATION = "金沢工業大学 情報工学科4年"
INTRO = ["身近なものに", "新しい体験を", "加える開発が", "好きです。"]

AWARDS = [
    {
        "contest": "THE HACK 2026 本戦",
        "prize": ["大賞"],
        "work": "Screact",
        "href": f"{SITE}/works/screact",
    },
    {
        "contest": "JPHACKS 2026 Award Day",
        "prize": ["審査委員特別賞・", "JPHACKS Innovator認定・", "合同会社DMM.com賞"],
        "work": "Re:Cooplay",
        "href": f"{SITE}/works/recooplay",
    },
    {
        "contest": "JPHACKS 2025 Award Day",
        "prize": ["審査委員特別賞・", "JPHACKS Innovator認定・", "企業賞3社"],
        "work": "4DX@HOME",
        "href": f"{SITE}/works/4dx-home",
    },
]

WORKS = [
    {
        "id": "screact",
        "title": "Screact",
        "summary": ["スマートフォンと", "PCだけで、", "普通の", "モニターや", "プロジェクターを", "指で",
                    "操作できるように", "する", "システム。"],
        "role": ["Androidの手指認識、", "UX設計、", "実機検証、", "発表、", "技術文書"],
        "start": ("2026", "7"),
        "end": None,
        "form": "Hackathon",
        "href": f"{SITE}/works/screact",
        "thumb": "screact.jpg",
        "thumb_alt": "Screactの紹介画像",
    },
    {
        "id": "recooplay",
        "title": "Re:Cooplay",
        "summary": ["一人用の", "PCゲームを", "改造せず、", "2〜4人で", "一つの", "キャラクターを",
                    "分担操作できる", "システム。"],
        "role": ["発案、", "全体設計、", "スマホ向け画面の実装、", "レビュー、", "README・仕様書"],
        "start": ("2026", "10"),
        "end": None,
        "form": "Hackathon",
        "href": "https://github.com/jphacks/kz_2613",
        "thumb": "recooplay.jpg",
        "thumb_alt": "Re:Cooplayの紹介画像",
    },
    {
        "id": "4dx-home",
        "title": "4DX@HOME",
        "summary": ["AIで", "映像を", "解析し、", "振動・光・風・水などの", "効果を", "映像に", "合わせて",
                    "再生する", "家庭用4Dシステム。"],
        "role": ["要件定義、", "全体設計、", "APIサーバー、", "Raspberry Piの通信・制御、", "BLE、",
                 "ESP32ファームウェア"],
        "start": ("2025", "10"),
        "end": None,
        "form": "Hackathon",
        "href": "https://github.com/jphacks/kz_2504",
        "thumb": "4dx-home.jpg",
        "thumb_alt": "4DX@HOMEの紹介動画のサムネイル",
    },
]

MORE = [
    {
        "id": "omoi",
        "title": "omoi",
        "summary": ["写真と", "文章から、", "思い出を", "飾れる", "レイヤーアートを", "作る"],
        "award": "Tornado 2026 NTTレゾナントテクノロジー賞",
        "href": "https://github.com/Ruaku1352/omoi",
    },
    {
        "id": "encounter",
        "title": "EnCounter",
        "summary": ["近くにいる", "人と", "気分・興味が", "合ったときに、", "振動で", "知らせる"],
        "award": "スマプロハッカソン2026 最優秀賞",
        "href": "https://github.com/razy6174/EnCounter",
    },
    {
        "id": "sleep-buster",
        "title": "Sleep Buster",
        "summary": ["起きられない", "人を、", "離れた", "友人が", "ロボットを", "操作して", "起こす"],
        "award": "Hackit 2025 最優秀賞",
        "href": "https://github.com/Saisei2004/WILDCARD",
    },
    {
        "id": "shortcut-manager",
        "title": "Shortcut Manager",
        "summary": ["Windowsの", "ショートカットキーに", "アプリや", "Webサイトを", "割り当てる"],
        "award": "v1.0.0 公開",
        "award_icon": False,
        "href": "https://github.com/Soki0909/windows-shortcut-manager",
    },
]

SKILLS = [
    ("言語", ["Python", "TypeScript", "Kotlin", "Rust", "C#", "C / C++", "Java", "Dart"]),
    ("通信・サーバー", ["WebSocket", "WebRTC", "BLE", "UDP", "MQTT", "FastAPI", "Node.js", "Firebase"]),
    ("アプリ・Web", ["React", "Astro", "Jetpack Compose", "Flutter", "Tauri", ".NET / WPF", "Chrome拡張"]),
    ("AI・画像", ["MediaPipe", "OpenCV", "Gemini API", "EfficientSAM"]),
    ("ハードウェア", ["Raspberry Pi", "ESP32", "Arduino", "LEGO EV3"]),
]

SOCIAL = [
    ("9me.dev", f"{SITE}/home"),
    ("Zenn", "https://zenn.dev/9me"),
    ("X", "https://x.com/9meeeeee"),
    ("note", "https://note.com/9me"),
    ("Mathlog", "https://mathlog.info/users/raIAdq0dpjYVwcKxGPieX40gx5n1"),
]

# ---------------------------------------------------------------------------
# 文字の幅の見積もり（折り返しと配置に使う。少し広めに見積もる）
# ---------------------------------------------------------------------------


def char_w(ch: str, mono: bool) -> float:
    if ord(ch) > 0x2E7F or ch in "・〜（）、。「」":
        return 1.0
    if mono:
        return 0.62
    if ch == " ":
        return 0.3
    if ch in "il.,:;!|'":
        return 0.3
    if ch in "frtjI()/-":
        return 0.4
    if ch in "mwMW@":
        return 0.9
    if ch.isupper():
        return 0.68
    if ch.isdigit():
        return 0.58
    return 0.56


def text_w(s: str, size: float, mono: bool = False, bold: bool = False) -> float:
    w = sum(char_w(c, mono) for c in s) * size
    return w * (1.06 if bold else 1.0)


def wrap(chunks: list[str], size: float, limit: float, bold: bool = False) -> list[str]:
    """文節（chunks）の切れ目でだけ折り返す。"""
    lines: list[str] = []
    cur = ""
    for c in chunks:
        if cur and text_w(cur + c, size, bold=bold) > limit:
            lines.append(cur)
            cur = c
        else:
            cur += c
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------------------
# 部品の形（9me.dev の部品と同じ形）
# ---------------------------------------------------------------------------

LOGO_VIEWBOX = (-0.3, -4.3, 49.1, 14.6)
LOGO = [
    ("k", 0.0, ["M0 -4h2.6v14h-2.6z", "M1.3 8.337L8.845 0L5.339 0L1.3 4.463z", "M2.666 4.89L5.679 10L8.817 10L4.567 2.79z"]),
    ("u", 9.9, ["M0 0h2.6v7.4h-2.6z", "M2.6 7.4L0 7.4A2.6 2.6 0 0 0 2.6 10z", "M2.6 7.4h4.8v2.6h-4.8z", "M7.4 0h2.6v10h-2.6z"]),
    ("m", 21.2, ["M0 0h2.6v10h-2.6z", "M2.6 0h4.1v2.6h-4.1z", "M6.7 2.6L9.3 2.6A2.6 2.6 0 0 0 6.7 0z", "M6.7 2.6h2.6v7.4h-2.6z",
                 "M9.3 0h4.1v2.6h-4.1z", "M13.4 2.6L16 2.6A2.6 2.6 0 0 0 13.4 0z", "M13.4 2.6h2.6v7.4h-2.6z"]),
    ("e", 38.5, ["M2.6 2.6L2.6 0A2.6 2.6 0 0 0 0 2.6z", "M2.6 0h4.8v2.6h-4.8z", "M7.4 2.6L10 2.6A2.6 2.6 0 0 0 7.4 0z",
                 "M7.4 2.6h2.6v3.605h-2.6z", "M2.6 3.995h4.8v2.21h-4.8z", "M0 2.6h2.6v4.8h-2.6z",
                 "M2.6 7.4L0 7.4A2.6 2.6 0 0 0 2.6 10z", "M2.6 7.4h7.01v2.6h-7.01z"]),
]

TROPHY = ["M4 2h12v3H4z", "M1 5h3v3A3 3 0 0 1 1 5z", "M16 5h3A3 3 0 0 1 16 8z", "M5 5h10v4H5z",
          "M5 9h5v5A5 5 0 0 1 5 9z", "M10 9h5a5 5 0 0 1-5 5z", "M9 14h2v2H9z", "M6 16h8v2H6z"]


def glasses_parts() -> tuple[str, list[tuple[str, str]]]:
    raw = (SRC / "glasses.svg").read_text(encoding="utf-8")
    vb = re.search(r'viewBox="([^"]+)"', raw).group(1)
    parts = re.findall(r'<path data-part="([a-z-]+)" d="([^"]+)"', raw)
    return vb, parts


# ---------------------------------------------------------------------------
# SVG の組み立て
# ---------------------------------------------------------------------------


def f(x: float) -> str:
    return f"{x:.2f}".rstrip("0").rstrip(".")


class Svg:
    def __init__(self, tier: Tier, theme: Theme):
        self.t = tier
        self.c = theme
        self.body: list[str] = []
        self.css: list[str] = []
        self.defs: list[str] = []

    def add(self, s: str) -> None:
        self.body.append(s)

    def text(self, x, y, s, *, size=None, color=None, weight=None, anchor=None, mono=False, spacing=None, extra=""):
        size = size or self.t.base
        attrs = [f'x="{f(x)}"', f'y="{f(y)}"', f'font-size="{f(size)}"']
        if color:
            attrs.append(f'fill="{color}"')
        if weight:
            attrs.append(f'font-weight="{weight}"')
        if anchor:
            attrs.append(f'text-anchor="{anchor}"')
        if mono:
            attrs.append(f"font-family='{MONO}'")
        if spacing:
            attrs.append(f'letter-spacing="{spacing}"')
        self.add(f"<text {' '.join(attrs)}{extra}>{s}</text>")

    def hline(self, y, x1=0, x2=None, strong=False):
        x2 = self.t.width if x2 is None else x2
        color = self.c.fg if strong else self.c.line
        self.add(f'<rect x="{f(x1)}" y="{f(y)}" width="{f(x2 - x1)}" height="1" fill="{color}"/>')

    def render(self, height: float, label: str) -> str:
        w = self.t.width
        css = "\n".join(self.css)
        reduce = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }" if self.css else ""
        defs = f"<defs>{''.join(self.defs)}</defs>" if self.defs else ""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{f(height)}" viewBox="0 0 {w} {f(height)}" role="img" aria-label="{escape(label)}">'
            f"<style>text {{ font-family: {SANS}; fill: {self.c.fg}; }}\n{css}\n{reduce}</style>"
            f"{defs}{''.join(self.body)}</svg>\n"
        )


def trophy(svg: Svg, x: float, y: float, size: float, color: str | None = None) -> None:
    s = size / 20
    color = color or svg.c.fg
    paths = "".join(f'<path d="{d}"/>' for d in TROPHY)
    svg.add(f'<g transform="translate({f(x)} {f(y)}) scale({f(s)})" fill="{color}" stroke="{color}" stroke-width="0.08">{paths}</g>')


def buddy(svg: Svg, x: float, floor: float, scale: float, *, item: str | None = None, cls: str = "") -> None:
    """相棒（9me.dev の Buddy と同じ形）。x は体の左端、floor は足の下の位置。"""
    c = svg.c
    parts = []
    if item == "flag":
        parts.append(f'<rect x="20" y="15" width="2.6" height="2" fill="{c.fg}"/>'
                     f'<rect x="22" y="-10" width="1.8" height="27" fill="{c.fg}"/>'
                     f'<path class="flag" d="M23.8 -10H31l-2.6 3.4L31 -3.2h-7.2z" fill="{c.fg}"/>')
    parts.append(f'<path d="M4 24V12a4 4 0 0 1 4-4h8a4 4 0 0 1 4 4v12z" fill="{c.fg}"/>')
    parts.append(f'<rect x="6" y="24" width="3.2" height="4" fill="{c.fg}"/><rect x="14.8" y="24" width="3.2" height="4" fill="{c.fg}"/>')
    parts.append(f'<g class="eyes" fill="{c.bg}"><rect x="8.2" y="13" width="2.6" height="4.2"/><rect x="13.2" y="13" width="2.6" height="4.2"/></g>')
    if item == "glasses":
        parts.append(f'<g fill="none" stroke="{c.bg}" stroke-width="1.1"><circle cx="9.5" cy="15.1" r="3.1"/><circle cx="14.5" cy="15.1" r="3.1"/></g>')
    tx = x - 4 * scale
    ty = floor - 28 * scale
    svg.add(f'<g transform="translate({f(tx)} {f(ty)}) scale({f(scale)})"><g class="{cls}">{"".join(parts)}</g></g>')


BLINK_CSS = """
.eyes rect { transform-box: fill-box; transform-origin: center; animation: blink 5.2s 3.4s infinite; }
@keyframes blink { 0%, 93%, 100% { transform: scaleY(1); } 95% { transform: scaleY(0.12); } }
"""

# ---------------------------------------------------------------------------
# 図 1：冒頭（ロゴ・所属・眼鏡・相棒）
# ---------------------------------------------------------------------------


def hero(tier: Tier, theme: Theme) -> tuple[str, float]:
    svg = Svg(tier, theme)
    W = tier.width
    rnd = random.Random(7)

    if tier.name == "wide":
        logo_s, logo_x, logo_y = 6.6, 0, 40
        aff_size, aff_y = 22, 182
        intro_lines, intro_y = ["".join(INTRO)], 214
        g_w, g_x, g_y = 250, 520, 18
        floor = 268
        bud_x, bud_s = 770, 2.0
    elif tier.name == "mid":
        logo_s, logo_x, logo_y = 5.4, 0, 36
        aff_size, aff_y = 20, 156
        intro_lines, intro_y = ["".join(INTRO)], 186
        g_w, g_x, g_y = 190, 400, 20
        floor = 238
        bud_x, bud_s = 560, 1.8
    else:
        logo_s, logo_x, logo_y = 4.4, 0, 30
        aff_size, aff_y = 18, 128
        intro_lines, intro_y = wrap(INTRO, tier.base, W - 70), 158
        g_w, g_x, g_y = 104, 236, 22
        floor = 158 + 24 * (len(intro_lines) - 1) + 36
        bud_x, bud_s = 296, 1.5

    # 床（相棒が立つ罫線）は、吹き出しが紹介文の下に来る高さ以上にする
    intro_bottom = intro_y + 24 * (len(intro_lines) - 1)
    if tier.name == "narrow":
        floor = intro_bottom + 12 + (tier.base + 16) + 12 + 20 * bud_s + 8

    # ロゴ：部品が散らばった所から組み上がる（9me.dev の入口と同じ考え方）
    # 移動量はロゴの座標（1 単位 ≒ logo_s px）で書く。文字ごとの位置は外側の g に持たせ、
    # transform 属性と CSS の transform がぶつからないようにする
    vx, vy, _, _ = LOGO_VIEWBOX
    i = 0
    pieces_g = []
    for _, lx, ds in LOGO:
        inner = []
        for d in ds:
            dx = rnd.uniform(-14, 14)
            dy = rnd.uniform(-10, 10)
            rot = rnd.choice([-90, -45, 45, 90, 180])
            svg.css.append(
                f"@keyframes p{i} {{ from {{ transform: translate({f(dx)}px, {f(dy)}px) rotate({rot}deg); opacity: 0; }} }}"
                f" .p{i} {{ animation: p{i} 1.1s {EASE_OUT} {f(0.15 + i * 0.045)}s both; }}"
            )
            inner.append(f'<path class="pc p{i}" d="{d}"/>')
            i += 1
        pieces_g.append(f'<g transform="translate({f(lx)} 0)">{"".join(inner)}</g>')
    svg.css.append(".pc { transform-box: fill-box; transform-origin: center; }")
    svg.add(
        f'<g transform="translate({f(logo_x - vx * logo_s)} {f(logo_y - vy * logo_s)}) scale({f(logo_s)})" fill="{theme.fg}" '
        f'stroke="{theme.fg}" stroke-width="0.14" stroke-linejoin="round">{"".join(pieces_g)}</g>'
    )

    # 所属とひとこと
    svg.text(0, aff_y, AFFILIATION, size=aff_size, weight=600)
    for k, line in enumerate(intro_lines):
        svg.text(0, intro_y + k * 24, line, color=theme.muted)

    # 眼鏡：ブリッジから外側へ組み上がる
    vb, parts = glasses_parts()
    gx0, gy0, gw, gh = (float(v) for v in vb.split())
    gs = g_w / gw
    order = {"bridge": 0, "lens-left": 1, "lens-right": 1, "temple-top": 2, "plug": 3}
    gparts = []
    for name, d in parts:
        k = order.get(name, 2)
        cls = f"g-{name}"
        svg.css.append(
            f"@keyframes {cls} {{ from {{ opacity: 0; transform: translateY(-14px) scale(0.96); }} }}"
            f" .{cls} {{ transform-box: fill-box; transform-origin: center; animation: {cls} 0.9s {EASE_OUT} {f(1.0 + k * 0.16)}s both; }}"
        )
        gparts.append(f'<path class="{cls}" d="{d}"/>')
    svg.add(
        f'<g transform="translate({f(g_x - gx0 * gs)} {f(g_y - gy0 * gs)}) scale({f(gs)})" fill="{theme.fg}" fill-rule="evenodd">'
        f'{"".join(gparts)}</g>'
    )

    # 相棒：罫線の下から顔を出し、まばたきする
    svg.hline(floor, strong=True)
    svg.defs.append(f'<clipPath id="above"><rect x="0" y="0" width="{W}" height="{f(floor)}"/></clipPath>')
    svg.css.append(
        "@keyframes rise { from { transform: translateY(60px); } }"
        f" .rise {{ animation: rise 0.7s {EASE_OUT} 2.3s both; }}"
    )
    svg.css.append(BLINK_CSS)
    svg.add('<g clip-path="url(#above)"><g class="rise">')
    buddy(svg, bud_x, floor, bud_s, item="glasses")
    svg.add("</g></g>")

    # 吹き出し（9me.dev の相棒の台詞）
    say = "いっしょに見ていこう"
    size = tier.base
    bw = text_w(say, size) + 22
    bh = size + 16
    bx = min(bud_x + 12 * bud_s - bw / 2, W - bw - 1)
    by = floor - 20 * bud_s - bh - 12
    tail_x = bud_x + 12 * bud_s
    svg.css.append(
        "@keyframes say { from { opacity: 0; transform: translateY(6px); } }"
        f" .say {{ animation: say 0.5s {EASE_OUT} 3.0s both; }}"
    )
    svg.add(
        f'<g class="say"><rect x="{f(bx)}" y="{f(by)}" width="{f(bw)}" height="{f(bh)}" rx="{f(bh / 2)}" '
        f'fill="{theme.bg}" stroke="{theme.fg}" stroke-width="1.2"/>'
        f'<path d="M{f(tail_x - 5)} {f(by + bh - 0.6)} L{f(tail_x)} {f(by + bh + 6)} L{f(tail_x + 5)} {f(by + bh - 0.6)}" '
        f'fill="{theme.bg}" stroke="{theme.fg}" stroke-width="1.2" stroke-linejoin="round"/>'
        f'<rect x="{f(tail_x - 4.4)}" y="{f(by + bh - 2)}" width="8.8" height="2" fill="{theme.bg}"/>'
    )
    svg.text(bx + bw / 2, by + bh / 2 + size * 0.36, say, size=size, anchor="middle")
    svg.add("</g>")

    alt = f"kume — {AFFILIATION}。{''.join(INTRO)}"
    return svg.render(floor + 1, alt), floor + 1


# ---------------------------------------------------------------------------
# 図 2：節の見出し
# ---------------------------------------------------------------------------

HEAD_ICONS = {
    "trophy": lambda svg, x, y, s: trophy(svg, x, y, s),
    "box": lambda svg, x, y, s: svg.add(
        f'<g transform="translate({f(x)} {f(y)}) scale({f(s / 20)})"><rect x="2" y="4" width="16" height="12" fill="none" '
        f'stroke="{svg.c.fg}" stroke-width="2"/><path d="M10 4v12" stroke="{svg.c.fg}" stroke-width="2"/></g>'),
    "flag": lambda svg, x, y, s: svg.add(
        f'<g transform="translate({f(x)} {f(y)}) scale({f(s / 20)})" fill="{svg.c.fg}"><rect x="4" y="1" width="2.2" height="18"/>'
        f'<path d="M6.2 1H17l-3.2 4.2L17 9.4H6.2z"/></g>'),
    "paper": lambda svg, x, y, s: svg.add(
        f'<g transform="translate({f(x)} {f(y)}) scale({f(s / 20)})"><rect x="4" y="1.5" width="12" height="17" fill="none" '
        f'stroke="{svg.c.fg}" stroke-width="2"/><path d="M7 6.5h6M7 10h6M7 13.5h4" stroke="{svg.c.fg}" stroke-width="1.6"/></g>'),
}


def heading(tier: Tier, theme: Theme, title: str, icon: str, more: str | None) -> tuple[str, float]:
    svg = Svg(tier, theme)
    size = tier.heading
    base = 40 + size
    HEAD_ICONS[icon](svg, 0, base - size * 0.5 - 10, 20)
    svg.text(30, base, title, size=size, weight=700)
    if more:
        svg.text(tier.width, base - 2, f"{more} →", color=theme.muted, anchor="end")
    rule = base + 12
    svg.hline(rule, strong=True)
    alt = title + (f"（{more}）" if more else "")
    return svg.render(rule + 1, alt), rule + 1


# ---------------------------------------------------------------------------
# 図 3：主な実績の 1 行
# ---------------------------------------------------------------------------


def award_row(tier: Tier, theme: Theme, a: dict) -> tuple[str, float]:
    svg = Svg(tier, theme)
    W = tier.width
    size = tier.base
    indent = 30
    link = f"{a['work']} →"
    lh = size * 1.6
    if tier.name == "wide":
        y = 32
        trophy(svg, 0, y - 14, 16)
        prize = "".join(a["prize"])
        svg.add(
            f'<text x="{indent}" y="{y}" font-size="{f(size)}"><tspan fill="{theme.muted}">{escape(a["contest"])}</tspan>'
            f'<tspan dx="8" font-weight="600">{escape(prize)}</tspan></text>'
        )
        svg.text(W, y, link, color=theme.muted, anchor="end")
        h = y + 19
    else:
        y = 30
        trophy(svg, 0, y - 14, 16)
        svg.text(indent, y, escape(a["contest"]), color=theme.muted)
        svg.text(W, y, escape(link), color=theme.muted, anchor="end")
        lines = wrap(a["prize"], size, W - indent, bold=True)
        for k, line in enumerate(lines):
            svg.text(indent, y + lh * (k + 1), escape(line), weight=600)
        h = y + lh * len(lines) + 18
    svg.hline(h - 1)
    alt = f"{a['contest']} {''.join(a['prize'])}（{a['work']}）"
    return svg.render(h, alt), h


# ---------------------------------------------------------------------------
# 図 4：代表作品の 1 行
# ---------------------------------------------------------------------------


def stamp(svg: Svg, x: float, y: float, w: dict) -> float:
    """形態の札（1 マス＝1 人。2 マスでチーム）と時期。

    札の幅は等幅の英字だけから決め、時期の文字は 1 つの <text> に流して、端末の書体の差で間が空かないようにする。
    """
    c = svg.c
    size = svg.t.base
    label = w["form"].upper()
    lw = text_w(label, size, mono=True) + size * 0.1 * len(label)
    bh = size + 10
    by = y - size * 0.8 - 5
    bw = 8 + 22 + lw + 8
    svg.add(f'<rect x="{f(x + 0.5)}" y="{f(by + 0.5)}" width="{f(bw - 1)}" height="{f(bh - 1)}" fill="none" stroke="{c.line}"/>')
    gy = by + bh / 2 - 3.5
    svg.add(f'<rect x="{f(x + 8)}" y="{f(gy)}" width="7" height="7" fill="{c.fg}"/><rect x="{f(x + 17)}" y="{f(gy)}" width="7" height="7" fill="{c.fg}"/>')
    svg.text(x + 30, y - 0.5, label, size=size, mono=True, spacing="0.1em", color=c.muted)
    sy, sm = w["start"]
    now = (
        f'<tspan dx="8" fill="{c.muted}">→</tspan><tspan dx="8" class="now">●</tspan>'
        f'<tspan dx="5" font-weight="600" letter-spacing="0.08em">NOW</tspan>'
        if w["end"] is None else ""
    )
    svg.add(f'<text x="{f(x + bw + 14)}" y="{f(y)}" font-size="{f(size)}"><tspan font-weight="600">{sy}年{sm}月</tspan>{now}</text>')
    return x + bw


NOW_CSS = """
.now { animation: now 2.2s cubic-bezier(0.22, 1, 0.36, 1) infinite; }
@keyframes now { 50% { fill-opacity: 0.2; } }
"""


def work_row(tier: Tier, theme: Theme, w: dict) -> tuple[str, float]:
    svg = Svg(tier, theme)
    W = tier.width
    size = tier.base
    lh = size * 1.6
    pad = 22
    img = base64.b64encode((SRC / w["thumb"]).read_bytes()).decode()
    svg.css.append(NOW_CSS)

    if tier.name == "narrow":
        tw, th = W, W * 9 / 16
        tx, ty = 0, pad
        x = 0
        y = ty + th + 34
        text_limit = W
    else:
        tw = 240 if tier.name == "wide" else 200
        th = tw * 9 / 16
        tx, ty = 0, pad
        x = tw + 24
        y = pad + tier.title - 2
        text_limit = W - x

    svg.add(
        f'<image x="{f(tx)}" y="{f(ty)}" width="{f(tw)}" height="{f(th)}" preserveAspectRatio="xMidYMid slice" '
        f'href="data:image/jpeg;base64,{img}"/>'
    )
    svg.add(f'<rect x="{f(tx + 0.5)}" y="{f(ty + 0.5)}" width="{f(tw - 1)}" height="{f(th - 1)}" fill="none" stroke="{theme.line}"/>')

    svg.text(x, y, escape(w["title"]), size=tier.title, weight=700)
    svg.text(W, y, "→", color=theme.muted, anchor="end")
    y += lh + 4
    for line in wrap(w["summary"], size, text_limit - 4):
        svg.text(x, y, escape(line))
        y += lh
    # 担当
    label_w = text_w("担当", size) + 10
    role_lines = wrap(w["role"], size, text_limit - label_w - 4)
    svg.text(x, y, "担当", color=theme.muted, weight=600)
    for k, line in enumerate(role_lines):
        svg.text(x + label_w, y + k * lh, escape(line), color=theme.muted)
    y += lh * len(role_lines) + 8
    stamp(svg, x, y, w)
    bottom = max(ty + th, y + 8) + pad
    svg.hline(bottom - 1)
    alt = f"{w['title']}：{''.join(w['summary'])} 担当：{''.join(w['role'])}。{w['start'][0]}年{w['start'][1]}月〜・ハッカソンでのチーム開発"
    return svg.render(bottom, alt), bottom


# ---------------------------------------------------------------------------
# 図 5：ほかの作品の 1 行
# ---------------------------------------------------------------------------


def more_row(tier: Tier, theme: Theme, m: dict) -> tuple[str, float]:
    svg = Svg(tier, theme)
    W = tier.width
    size = tier.base
    lh = size * 1.6
    y = 16 + size
    if tier.name == "narrow":
        svg.text(0, y, escape(m["title"]), size=size + 1, weight=700)
        svg.text(W, y, "→", color=theme.muted, anchor="end")
        y += lh
        for line in wrap(m["summary"], size, W - 4):
            svg.text(0, y, escape(line))
            y += lh
        ax = 0
    else:
        col = 190 if tier.name == "wide" else 160
        svg.text(0, y, escape(m["title"]), size=size + 1, weight=700)
        svg.text(W, y, "→", color=theme.muted, anchor="end")
        for k, line in enumerate(wrap(m["summary"], size, W - col - 30)):
            svg.text(col, y + k * lh, escape(line))
        y += lh * max(1, len(wrap(m["summary"], size, W - col - 30)))
        ax = col
    if m.get("award_icon", True):
        trophy(svg, ax, y - size * 0.85, size * 0.95, theme.muted)
        svg.text(ax + size + 6, y, escape(m["award"]), color=theme.muted)
    else:
        svg.text(ax, y, escape(m["award"]), color=theme.muted)
    h = y + 18
    svg.hline(h - 1)
    alt = f"{m['title']}：{''.join(m['summary'])}。{m['award']}"
    return svg.render(h, alt), h


# ---------------------------------------------------------------------------
# 図 6：技術
# ---------------------------------------------------------------------------


def skills(tier: Tier, theme: Theme) -> tuple[str, float]:
    svg = Svg(tier, theme)
    W = tier.width
    size = tier.base
    tag_h = size + 14
    gap = 6
    y = 18
    stacked = tier.name == "narrow"
    col = 0 if stacked else (150 if tier.name == "wide" else 132)
    for k, (cat, items) in enumerate(SKILLS):
        if stacked:
            svg.text(0, y + size, escape(cat), color=theme.muted, weight=600)
            y += size + 12
            x0 = 0
        else:
            svg.text(0, y + tag_h / 2 + size * 0.36, escape(cat), color=theme.muted, weight=600)
            x0 = col
        x = x0
        row_y = y
        for it in items:
            tw = text_w(it, size) + 18
            if x > x0 and x + tw > W:
                x = x0
                row_y += tag_h + gap
            svg.add(f'<rect x="{f(x + 0.5)}" y="{f(row_y + 0.5)}" width="{f(tw - 1)}" height="{f(tag_h - 1)}" fill="none" stroke="{theme.line}"/>')
            svg.text(x + tw / 2, row_y + tag_h / 2 + size * 0.36, escape(it), anchor="middle")
            x += tw + gap
        y = row_y + tag_h + 16
        if k < len(SKILLS) - 1:
            svg.hline(y - 0.5)
            y += 16
    alt = "使ってきた技術：" + " ／ ".join(f"{c}：{'、'.join(i)}" for c, i in SKILLS)
    return svg.render(y + 2, alt), y + 2


# ---------------------------------------------------------------------------
# 図 7：締め
# ---------------------------------------------------------------------------


def footer(tier: Tier, theme: Theme) -> tuple[str, float]:
    svg = Svg(tier, theme)
    W = tier.width
    floor = 64
    svg.css.append(BLINK_CSS)
    svg.css.append(
        ".flag { transform-box: fill-box; transform-origin: left center; animation: wave 3.2s ease-in-out 2s infinite; }"
        " @keyframes wave { 0%, 70%, 100% { transform: scaleX(1); } 80% { transform: scaleX(0.7); } 90% { transform: scaleX(1.05); } }"
    )
    bud_s = 1.4
    buddy(svg, 0, floor, bud_s, item="flag")
    svg.hline(floor, strong=True)
    # 小さなロゴ
    s = 2.2
    vx, vy, _, _ = LOGO_VIEWBOX
    paths = "".join(
        f'<g transform="translate({f(lx)} 0)">' + "".join(f'<path d="{d}"/>' for d in ds) + "</g>" for _, lx, ds in LOGO
    )
    svg.add(f'<g transform="translate({f(-vx * s)} {f(floor + 22 - vy * s)}) scale({f(s)})" fill="{theme.fg}" stroke="{theme.fg}" stroke-width="0.14" stroke-linejoin="round">{paths}</g>')
    svg.text(W, floor + 44, "ポートフォリオ 9me.dev →", anchor="end", weight=600)
    h = floor + 56
    return svg.render(h, "kume のポートフォリオ 9me.dev へ"), h


# ---------------------------------------------------------------------------
# README の組み立て
# ---------------------------------------------------------------------------


def picture_set(name: str, alt: str) -> str:
    out = []
    for k, t in enumerate(TIERS):
        a = escape(alt) if k == 0 else ""
        out.append(
            f'<picture><source media="{t.hide_media}" srcset="{REL}/hide.svg" width="0" height="0">'
            f'<source media="(prefers-color-scheme: dark)" srcset="{REL}/{name}-{t.name}-dark.svg">'
            f'<img src="{REL}/{name}-{t.name}-light.svg" width="100%" alt="{a}"></picture>'
        )
    return "".join(out)


def build() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    (OUT / "hide.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0"/>\n', encoding="utf-8")

    alts: dict[str, str] = {}

    def emit(name: str, fn, *args) -> None:
        for t in TIERS:
            for th in THEMES:
                svg, _ = fn(t, th, *args)
                (OUT / f"{name}-{t.name}-{th.name}.svg").write_text(svg, encoding="utf-8")
                alts[name] = re.search(r'aria-label="([^"]*)"', svg).group(1)

    emit("hero", hero)
    emit("head-awards", heading, "主な実績", "trophy", "受賞・発表の一覧")
    for k, a in enumerate(AWARDS):
        emit(f"award-{k + 1}", award_row, a)
    emit("head-works", heading, "代表作品", "box", "すべての作品")
    for w in WORKS:
        emit(f"work-{w['id']}", work_row, w)
    emit("head-more", heading, "ほかの作品", "flag", None)
    for m in MORE:
        emit(f"more-{m['id']}", more_row, m)
    emit("head-skills", heading, "使ってきた技術", "paper", None)
    emit("skills", skills)
    emit("footer", footer)

    from html import unescape

    def pic(name: str) -> str:
        return picture_set(name, unescape(alts[name]))

    def linked(name: str, href: str) -> str:
        return f'<a href="{href}">{pic(name)}</a>'

    social = " ・ ".join(f'<a href="{u}">{escape(n)}</a>' for n, u in SOCIAL)
    parts = [
        "<!-- このファイルは scripts/readme/build.py が生成する。直接編集しない。 -->",
        "",
        f"<p>{pic('hero')}</p>",
        "",
        f"<p>{social}</p>",
        "",
        "<p>" + "<br>".join(
            [linked("head-awards", f"{SITE}/about#awards")]
            + [linked(f"award-{k + 1}", a["href"]) for k, a in enumerate(AWARDS)]
        ) + "</p>",
        "",
        "<p>" + "<br>".join(
            [linked("head-works", f"{SITE}/works")] + [linked(f"work-{w['id']}", w["href"]) for w in WORKS]
        ) + "</p>",
        "",
        "<p>" + "<br>".join([pic("head-more")] + [linked(f"more-{m['id']}", m["href"]) for m in MORE]) + "</p>",
        "",
        "<p>" + "<br>".join([pic("head-skills"), pic("skills")]) + "</p>",
        "",
        f"<p>{linked('footer', f'{SITE}/home')}</p>",
        "",
    ]
    (ROOT / "README.md").write_text("\n".join(parts), encoding="utf-8")
    check()
    print(f"wrote {len(list(OUT.glob('*.svg')))} svg files and README.md")


def check() -> None:
    """どの版も、いちばん縮んだときに文字が MIN_TEXT 以上になるかを確かめる。"""
    bad = []
    for t in TIERS:
        scale = min(1.0, MIN_COLUMN[t.name] / t.width)
        for p in OUT.glob(f"*-{t.name}-*.svg"):
            sizes = [float(v) for v in re.findall(r'font-size="([0-9.]+)"', p.read_text(encoding="utf-8"))]
            if sizes and min(sizes) * scale < MIN_TEXT:
                bad.append(f"{p.name}: {min(sizes)}px x {scale:.3f} = {min(sizes) * scale:.2f}px")
    if bad:
        raise SystemExit("文字が小さすぎる:\n" + "\n".join(bad))


if __name__ == "__main__":
    build()
