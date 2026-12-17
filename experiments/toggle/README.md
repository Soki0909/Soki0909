# SVG の切り替えの検証

## 1. SVG の中の操作（img として読み込む）

緑に変われば、その方式が効いています。

<img src="svg-interactive.svg" width="420" alt="SVG 内の操作の検証">

## 2. インライン SVG

<svg width="100" height="30"><rect width="100" height="30" fill="#1f883d"/></svg>

## 3. details / summary（summary に img）

<details>
<summary><img src="btn-works-off.svg" width="140" alt="ハッカソン作品"></summary>
<img src="panel-works.svg" width="420" alt="パネル：ハッカソン作品">
</details>

## 4. details / summary（summary に picture）

<details>
<summary><picture><source media="(prefers-color-scheme: dark)" srcset="btn-projects-on.svg"><img src="btn-projects-off.svg" width="140" alt="個人開発"></picture></summary>
<img src="panel-projects.svg" width="420" alt="パネル：個人開発">
</details>

## 5. details name（排他）と open

<details name="tab" open>
<summary><img src="btn-works-off.svg" width="140" alt="ハッカソン作品"></summary>
<img src="panel-works.svg" width="420" alt="パネル：ハッカソン作品">
</details>
<details name="tab">
<summary><img src="btn-projects-off.svg" width="140" alt="個人開発"></summary>
<img src="panel-projects.svg" width="420" alt="パネル：個人開発">
</details>

## 6. リンクで別ページへ（タブ風）

<p><a href="tab-works.md"><img src="btn-works-off.svg" width="140" alt="ハッカソン作品"></a> <a href="tab-projects.md"><img src="btn-projects-off.svg" width="140" alt="個人開発"></a></p>

## 7. 時間で切り替え（CSS アニメーション）

<img src="carousel.svg" width="420" alt="時間で切り替わる図">
