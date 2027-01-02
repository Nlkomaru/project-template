# Docs Styling Rules

## 技術スタック

`docs/` は以下の構成で構築する。

- `TanStack Start`
- ヘッドレス `fumadocs-core` / `fumadocs-mdx`（MDX ビルド・Shiki・ページツリー・TOC・静的検索のみ利用し、`fumadocs-ui` は使わない）
- `Vite-Plus`（ビルド / Lint / Format）
- `Panda CSS`（`preflight: true`、プレフィックス `pt`、Tailwind CSS は使わない）

## テーマ方針

- **ライトテーマ専用**とする。ダークテーマの実装・追加は禁止。
  - `.dark` CSS ルールを書かない（ビルド出力 CSS にも含めない）。
  - テーマプロバイダや切り替え UI を置かない。
  - `docs/panda.config.ts` の `globalCss` で `html { color-scheme: light; }` を指定する。

## 装飾の抑制（Editorial Restraint）

- 情報を持たないピルタグ、ALL-CAPS の eyebrow ラベル、順序でない番号（`01 / 02 / 03`）、ナビゲーションの装飾アイコン（ページタイトルや見出しに書く絵文字は可）、中黒（`·`）で連結したメタ文字列、枠付きインラインコード（`border` あり）を追加しない。
- 余白・タイポグラフィ・下線スイープで階層を示し、反転サーフェス（`bg.secondary` `#141924`）はアクティブナビ項目や重要な注意喚起に限定する。

## OKLCH デザイントークン

トークンの正本は `docs/panda.config.ts` とし、Figma の `Light` モード変数と同期する。

| Token | OKLCH | Hex |
| --- | --- | --- |
| `bg.default` | `oklch(1 0 0)` | `#ffffff` |
| `bg.secondary` | `oklch(0.2137 0.0231 265.53)` | `#141924` |
| `bg.secondaryHover` | `oklch(0.2659 0.0335 266.89)` | `#1e2536` |
| `bg.plate` | `oklch(0.9876 0.0017 247.84)` | `#fafbfc` |
| `bg.wash` | `oklch(0.9662 0.0034 247.86)` | `#f2f4f6` |
| `fg.default` | `oklch(0 0 0)` | `#000000` |
| `fg.secondary` | `oklch(1 0 0)` | `#ffffff` |
| `fg.sub` | `oklch(0.531 0.0205 253.45)` | `#646d78` |
| `fg.faint` | `oklch(0.7863 0.012 252.11)` | `#b4bac1` |
| `border.rule` | `oklch(0.9447 0.0052 247.88)` | `#eaedf0` |
| `border.underline` | `oklch(0.8806 0.0081 253.86)` | `#d4d8dd` |
| `accent.default` | `oklch(0.5771 0.2152 27.33)` | `#dc2626` |
| `accent.bright` | `oklch(0.6368 0.2078 25.33)` | `#ef4444` |
| `accent.deep` | `oklch(0.4421 0.1629 27.12)` | `#991919` |
| `accent.soft` | `oklch(0.9705 0.0129 17.38)` | `#fef2f2` |

`globalCss` ではトークン名（`"bg.default"` や `"sans"`）が解決されないため、`token(colors.bg.default)` / `token(fonts.sans)` の形式で参照する。

## フォント

- 欧文: `Outfit Rounded`、和文: `GenJyuuGothicP`（ともに Medium / Bold）
- `docs/src/assets/fonts/` のファイルを `docs/src/styles/fonts.css` で読み込んで同梱する。`LICENSE.txt` を消さない。
- `Outfit Rounded` は `outfit-rounded/build.py` の生成物なので、直接編集せずスクリプトを直して再生成する。
- 外部のフォント CDN は使わない。

## 改行

- 本文・見出し・目次は BudouX（`docs/src/lib/phrases.ts`）で文節ごとに `<wbr>` を入れ、`word-break: keep-all` で文節の途中の改行を防ぐ。分割はビルド時に行い、ブラウザへ BudouX を送らない。

## 画像

- PNG・JPEG・WebP・AVIF には、ビルド時に `docs/src/lib/image-placeholder.ts` が幅・高さと BlurHash のぼかしを付ける。デコードもビルド時に済ませ、ブラウザへ `blurhash` を送らない。
- MDX では `![説明](./photo.webp)` と書く。部品では `?placeholder` 付きで import し、`docs/src/components/image.tsx` の `Image` に渡す。URL の文字列を `<img>` に直接書くと、ぼかしは付かない。
- 透過画像には幅と高さだけを付ける（ぼかしが透けて残るため）。

## モーション・装飾

- 本文リンクには `blog.nikomaru.dev` 着想の下線スイープアニメーションを適用する（イージング: `cubic-bezier(0.22, 0.9, 0.3, 1)`）。
- すべてのアニメーションで `@media (prefers-reduced-motion: reduce)` を尊重する。
- 引用（`「 」` コーナー括弧）、区切り線（中央 `＊` 装飾）、コードブロック（枠なし・`bg.wash` の面）の編集デザインを維持する。

### ページ遷移 (View Transitions)

- `docs/src/router.tsx` の `defaultViewTransition` で、パスが変わる遷移だけに適用する（ページ内の見出し移動には適用しない）。
- View Transition で撮影するのはサイドバーのアクティブ項目だけにする。ページタイトルは移動させない。`root` やサイドバー全体を撮影すると、アニメーション中にリンクを押せなくなる。
- 本文は `.docs-enter`（420ms）でフェードインさせる。初回表示では動かさない。

### サイドバーの構成

- ページはグループ見出し（`---見出し---`）とフォルダで整理し、並びは各フォルダの `meta.json` で管理する。トップに平らに並べない。
- 書き方は `docs/content/docs/getting-started/local-development.mdx` の「ページを追加する」を参照する。

### Smooth Scroll (`lenis`)

- `docs/src/components/smooth-scroll.tsx` で `lenis` を有効化する。
- `prefers-reduced-motion: reduce` 環境では自動的に無効化し、`<dialog>` は `prevent`（または `data-lenis-prevent`）でネイティブスクロールを維持する。
- サイドバー・TOC・`<pre>`・表は `allowNestedScroll` に任せる。`prevent` や `data-lenis-prevent` を付けると、その上で縦ホイールを回してもページが動かなくなる。横スクロール領域に `overscroll-behavior: contain` を付けた場合も同じ症状になる。

### 角丸 (`corner-shape: squircle`)

- カード・ナビ項目・コードブロック・ダイアログ・`.surface-secondary` 等の矩形 UI には `corner-shape: squircle` を適用する（未対応ブラウザは `border-radius` にフォールバックする）。
- 角丸の値は `radii` トークン（`var(--pt-radii-sm | md | lg | xl | full)`）を使い、px を直書きしない。
- 真円要素（`border-radius: 50%`・ドット・ステップの丸バッジ等）と、`radii.full` の丸型ボタンには適用しない。
- 主な操作のボタンは `.docs-button`（MDX では `<Button href>`）を使う。通常の移動は本文リンクにする。
