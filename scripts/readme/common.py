"""build.py と stats.py で共通に使う、版・配色・文字の見積もり・SVG の組み立て。"""

from __future__ import annotations

import re
from dataclasses import dataclass
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = Path(__file__).resolve().parent / "src"
OUT = ROOT / "assets" / "readme"
REL = "assets/readme"

# ---------------------------------------------------------------------------
# 版（本文欄の幅で区切る）
#
# プロフィール画面の README 欄の幅は、画面の幅（スクロールバー込み）に対して次のとおり（2026-12-15 に Chrome で実測）。
#   〜767px : 画面幅 − 97     768〜1011px : 画面幅 − 385     1012px〜 : 画面幅 − 449（上限 846）
# 本文欄 340px 未満を xs、340〜499px を narrow、500〜719px を mid、720px 以上を wide とし、画面の幅に直したのが下の条件。
# xs と narrow は同じ並べ方（kind）で、描く幅だけが違う。1 枚で広い範囲を受け持つと、文字が小さくも大きくもなりすぎるため。
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Tier:
    name: str
    kind: str  # 並べ方の系統（narrow・mid・wide）
    width: int
    hide_media: str  # この版を使わない画面の幅
    base: float  # 本文の文字（いちばん縮んでも 12.5px 以上になる大きさ）
    title: float
    heading: float
    columns: int  # カードを横に並べる数


TIERS = [
    Tier("xs", "narrow", 300, "(min-width: 437px)", 15.8, 18, 20, 1),
    Tier("narrow", "narrow", 420, "(max-width: 436px), (min-width: 597px) and (max-width: 767px), (min-width: 885px)", 15.5, 18, 20, 1),
    Tier("mid", "mid", 620, "(max-width: 596px), (min-width: 768px) and (max-width: 884px), (min-width: 1169px)", 15.6, 19, 21, 2),
    Tier("wide", "wide", 846, "(max-width: 1168px)", 15, 19, 22, 2),
]

# 各版がいちばん縮むときの本文欄の幅（xs は幅 320px のスマホでスクロールバーなし：320 − 81）
MIN_COLUMN = {"xs": 239, "narrow": 340, "mid": 500, "wide": 720}
MIN_TEXT = 12.5

# 2 列のカードは本文欄の 49.9% ずつ、空白を挟まずに並べる（丸めで次の行に落ちないよう合計 99.8%）。
# 列の間の空きは各カードの SVG の中に持たせ、左右の端は本文欄の端にそろえる
CARD_RATIO = 0.499
CARD_GUTTER = 12


@dataclass(frozen=True)
class Theme:
    name: str
    fg: str
    muted: str
    line: str
    surface: str  # 強調の帯
    bg: str


THEMES = [
    Theme("light", "#0c0c0c", "#5f5f5f", "#e1e1e1", "#f2f2f1", "#ffffff"),
    Theme("dark", "#ececec", "#9198a1", "#30363d", "#1a1f27", "#0d1117"),
]

SANS = (
    '-apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, '
    '"Hiragino Sans", "Hiragino Kaku Gothic ProN", "Yu Gothic UI", "Yu Gothic", Meiryo, '
    '"Noto Sans JP", sans-serif'
)
MONO = 'ui-monospace, SFMono-Regular, "SF Mono", Menlo, Consolas, "Liberation Mono", monospace'
EASE_OUT = "cubic-bezier(0.22, 1, 0.36, 1)"

# ---------------------------------------------------------------------------
# 文字の幅の見積もり（折り返しと配置に使う。和文は全角 1 字として広めに見積もる）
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
    return sum(char_w(c, mono) for c in s) * size * (1.06 if bold else 1.0)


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


def f(x: float) -> str:
    return f"{x:.2f}".rstrip("0").rstrip(".")


class Svg:
    def __init__(self, tier: Tier, theme: Theme, width: float | None = None):
        self.t = tier
        self.c = theme
        self.w = width if width is not None else tier.width
        self.body: list[str] = []
        self.css: list[str] = []
        self.defs: list[str] = []

    def add(self, s: str) -> None:
        self.body.append(s)

    def text(self, x, y, s, *, size=None, color=None, weight=None, anchor=None, mono=False, spacing=None):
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
        self.add(f"<text {' '.join(attrs)}>{escape(s)}</text>")

    def hline(self, y, x1=0, x2=None, strong=False):
        x2 = self.w if x2 is None else x2
        color = self.c.fg if strong else self.c.line
        self.add(f'<rect x="{f(x1)}" y="{f(y)}" width="{f(x2 - x1)}" height="1" fill="{color}"/>')

    def render(self, height: float, label: str) -> str:
        css = "\n".join(self.css)
        reduce = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }" if self.css else ""
        defs = f"<defs>{''.join(self.defs)}</defs>" if self.defs else ""
        w = f(self.w)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{f(height)}" viewBox="0 0 {w} {f(height)}" '
            f'role="img" aria-label="{escape(label)}">'
            f"<style>text {{ font-family: {SANS}; fill: {self.c.fg}; }}\n{css}\n{reduce}</style>"
            f"{defs}{''.join(self.body)}</svg>\n"
        )


def picture_set(name: str, alt: str, widths: dict[str, str] | None = None) -> str:
    """版ごとの <picture> を隙間なく並べる。使わない版は大きさ 0 の hide.svg に差し替えて消す。

    テーマの条件は別の <source> に分ける（GitHub は外観を固定した利用者に対し、
    テーマの条件を含む media を丸ごと書き換えるため）。
    """
    out = []
    for k, t in enumerate(TIERS):
        a = escape(alt) if k == 0 else ""
        w = (widths or {}).get(t.kind, "100%")
        out.append(
            f'<picture><source media="{t.hide_media}" srcset="{REL}/hide.svg" width="0" height="0">'
            f'<source media="(prefers-color-scheme: dark)" srcset="{REL}/{name}-{t.name}-dark.svg">'
            f'<img src="{REL}/{name}-{t.name}-light.svg" width="{w}" alt="{a}"></picture>'
        )
    return "".join(out)


def check(names: list[str] | None = None, shrink: dict[str, dict[str, float]] | None = None) -> None:
    """どの版も、いちばん縮んだときに文字が MIN_TEXT 以上になるかを確かめる。

    shrink には、本文欄の幅より狭く置く図の名前と、版の系統（kind）ごとの幅の割合を渡す。
    """
    bad = []
    for t in TIERS:
        base_scale = min(1.0, MIN_COLUMN[t.name] / t.width)
        for p in OUT.glob(f"*-{t.name}-*.svg"):
            if names and not any(p.name.startswith(n + "-") for n in names):
                continue
            ratio = next((r[t.kind] for n, r in (shrink or {}).items() if p.name.startswith(n + "-")), 1.0)
            scale = base_scale * ratio
            sizes = [float(v) for v in re.findall(r'font-size="([0-9.]+)"', p.read_text(encoding="utf-8"))]
            if sizes and min(sizes) * scale < MIN_TEXT:
                bad.append(f"{p.name}: {min(sizes)}px x {scale:.3f} = {min(sizes) * scale:.2f}px")
    if bad:
        raise SystemExit("文字が小さすぎる:\n" + "\n".join(bad))
