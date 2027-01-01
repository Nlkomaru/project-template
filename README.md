# project-template

`app/`（任意スタック）・`docs/`（ヘッドレス Fumadocs + TanStack Start + Panda CSS）・`.github/`（CI / PR プレビュー / Cloudflare デプロイ）を備えた汎用プロジェクトテンプレートです。

## ディレクトリ構成

```text
.
├── app/                # 本体プロジェクト（初期状態は Python / uv のプレビュー生成サンプル）
├── docs/               # ドキュメントサイト（fumadocs-core/mdx + TanStack Start + Vite-Plus + Panda CSS）
├── .github/            # GitHub Actions ワークフロー・R2 プレビュー用スキーマ・補助スクリプト
├── .agents/rules/      # エージェント向けプロジェクトルール（正本）
├── AGENTS.md           # エージェント向けインデックス
├── CLAUDE.md           # Claude Code 用 @import
└── Taskfile.yml        # ローカルタスクランナー
```

Unity プロジェクトをルートに置く場合は `app/` の代わりに `Assets/` / `Packages/` / `ProjectSettings/` を配置し、`docs/` を `~docs/` へ移動してください。詳細は [.agents/rules/00_project.md](.agents/rules/00_project.md) を参照してください。

## デザイン (Figma)

- Figma URL: https://www.figma.com/design/O5nJcEXmjQOaNYYWRfKymA/project-template?node-id=0-1&t=1HtyRBEesFiFprTH-1
- fileKey: `O5nJcEXmjQOaNYYWRfKymA`

正本は [.agents/rules/00_project.md](.agents/rules/00_project.md) の `## Design (Figma)` です。派生リポジトリではデザイン作業前に必ず実プロジェクトの URL へ更新してください。

## クイックスタート

```bash
# ドキュメントサイト開発サーバー
task docs

# アプリのテスト・プレビュー成果物生成
task app:test
task app:preview

# すべてのローカル検証（docs の check/typecheck/build/dry-run + app テスト）
task check
```

`docs/` 初回セットアップ時は `pnpm --dir docs install` を実行してください。

## 初回 Cloudflare デプロイ（Bootstrap）

PR プレビュー（`cf workers versions create`）は、対象 Worker が Cloudflare 上に存在しないと失敗します。新規リポジトリ作成後や Worker 名変更後は、先にローカル CLI から初回デプロイを実行してください。

```bash
pnpm --dir docs run build
pnpm --dir docs run deploy
```

またはビルド済み成果物に対して直接 `pnpx cf deploy out --mode production` を実行できます。`wrangler` は使用しません。

- プレビューが「Worker 未作成」で失敗した場合、初回デプロイ目的で PR をマージせず、先に上記コマンドで Worker を作成して `preview` を再実行してください。

## テンプレート派生時の更新チェックリスト

1. [.agents/rules/00_project.md](.agents/rules/00_project.md): Repository、Docs Worker 名、CI Preview Base URL、Figma URL、`fileKey`
2. `README.md`: リポジトリ名、概要、Figma URL
3. `docs/package.json`: `name`
4. `docs/cloudflare.config.ts`: `worker.name`（`workersDev: true`・`previewUrls: true` は維持）
5. `docs/src/lib/shared.ts`: `appName`・`gitConfig`
6. `.github/workflows/preview.yml` / `.github/workflows/deploy-docs.yml`: `nlkomaru/secret-manager@v2` の `project`
7. `.github/release-drafter.yml`: `name-template`
8. `app/`: 実プロジェクトのコードに差し替え、CI ワークフローと `Taskfile.yml` のコマンドを更新
