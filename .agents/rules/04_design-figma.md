# Design & Figma Rules

UI、ドキュメントレイアウト、コンポーネント、ビジュアル要素を設計または変更する際は、必ず **Figma**（Figma MCP）を併用する。

## 正本 URL の管理場所

- 正本: `.agents/rules/00_project.md` の `## Design (Figma)` セクション
- ミラー: `README.md`

## URL 未設定時の手順（Missing URL Protocol）

デザイン関連作業を開始する前に、必ず `.agents/rules/00_project.md` の `## Design (Figma)` を確認する。

- 派生リポジトリにおいて URL が未記載・空欄、またはテンプレート元の `project-template` のままになっている場合は、**作業を停止してユーザーに Figma URL を確認する**。
- URL を推測したり、管理外の別ファイルへ記録したりしない。
- ユーザーから URL を受け取ったら、直ちに `.agents/rules/00_project.md` と `README.md` の両方へ記録してから作業を進める。

## Figma 運用ルール

- 色・角丸・余白は Figma Variables で管理し、**`Light` モード単一**（ダークモード禁止）で `docs/panda.config.ts` と同期させる。
- フレーム名は `<Screen> / <Width or State>` の形式にする（例: `Docs / Desktop (1440px)`、`Foundations / Tokens & Components`）。
- ラスタースクリーンショットの貼り付けで済ませず、Auto Layout と変数バインドを用いた編集可能なレイヤーで構成する。
- 実装の `Outfit Rounded` / `GenJyuuGothicLP` は Figma に無いため、`Outfit` / `Zen Maru Gothic` で代用する。派生先で Figma に無いフォントを採用する場合は、代替フォントと本番指定フォントの対応を Foundations 内に明記する。
