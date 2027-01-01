# Agent Instructions

`project-template` は、`app/`（任意スタック）・`docs/`（Fumadocs + TanStack Start）・`.github/`（CI / PR プレビュー / Cloudflare デプロイ）を備えた汎用リポジトリテンプレートです。

作業内容に応じて、着手前に該当する `.agents/rules/` のルールファイルを必ず読んでください。

## ルール一覧

- [.agents/rules/00_project.md](.agents/rules/00_project.md) — ディレクトリ構成、スタック差し替え方針（Unity `~docs/` 例外を含む）、Canonical Project Metadata、Figma 正本 URL、テンプレート派生チェックリスト
- [.agents/rules/01_cloudflare-deploy.md](.agents/rules/01_cloudflare-deploy.md) — `cf` CLI 利用強制、バージョン固定、テレメトリ無効化、初回デプロイ手順、マージ禁止事項
- [.agents/rules/02_secrets-preview-ci.md](.agents/rules/02_secrets-preview-ci.md) — `nlkomaru/secret-manager@v2`（OIDC）、`varlock` `.env.schema`、`ci.nikomaru.dev` R2 アップロード規約
- [.agents/rules/03_docs-styling.md](.agents/rules/03_docs-styling.md) — `docs/` 技術スタック、ライトテーマ専用方針、OKLCH トークン、フォント、リンク下線スイープ
- [.agents/rules/04_design-figma.md](.agents/rules/04_design-figma.md) — Figma MCP 運用、正本 URL 確認手順、Variables 同期、フレーム命名、フォントフォールバック

## 主要コマンド

```bash
task check        # docs 検証・ビルド + app テスト
task docs         # docs 開発サーバー
task docs:deploy  # docs 本番デプロイ（初回はローカル CLI で実行）
task app:test     # app テスト実行
task app:preview  # app プレビュー成果物生成
```
