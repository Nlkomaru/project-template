# Project Overview & Rules

## ディレクトリ構成

このリポジトリは技術スタックを固定しない汎用プロジェクトテンプレートである。

```text
.
├── app/                # 本体プロジェクト（任意のスタックに差し替え）
├── docs/               # ヘッドレス Fumadocs + TanStack Start + Panda CSS ドキュメントサイト
├── .github/            # CI / PR プレビュー / デプロイ / リリース自動化
│   ├── env/ci-preview/ # R2 プレビューアップロード用 varlock スキーマ
│   ├── scripts/        # CI 補助スクリプト
│   └── workflows/      # GitHub Actions ワークフロー
├── .agents/rules/      # エージェント共通ルール（正本）
├── AGENTS.md           # エージェント向けインデックス
├── CLAUDE.md           # Claude Code 用 @import 入口
└── Taskfile.yml        # ローカル開発タスクランナー
```

### スタック差し替え方針

`app/` には初期状態で Python (`uv`) の軽量プレビュー生成サンプルを置いている。実プロジェクトでは Unity / Web / Tauri / Python / Rust / Go など任意のスタックに置き換えてよい。

- **Unity プロジェクトを扱う場合の例外**: Unity は `Assets/`・`Packages/`・`ProjectSettings/` をリポジトリルートに配置する必要がある。その場合は `app/` を廃止してルートに Unity プロジェクトを置き、ドキュメントサイトを `~docs/` へ移動する（`~` 接頭辞により Unity のインポート対象から除外される）。併せて `.github/workflows/*.yml`、`Taskfile.yml`、`.agents/rules/` の `docs/` パスを `~docs/` に更新する。

## Canonical Project Metadata

テンプレートから新規リポジトリを作成した際は、以下の値を実プロジェクトのものへ更新すること。

- **Repository**: `Nlkomaru/project-template`
- **Docs Cloudflare Worker**: `project-template-docs`
- **CI Preview Base URL**: `https://ci.nikomaru.dev/project-template`

## Design (Figma)

- **Figma URL**: `https://www.figma.com/design/O5nJcEXmjQOaNYYWRfKymA/project-template?node-id=0-1&t=1HtyRBEesFiFprTH-1`
- **fileKey**: `O5nJcEXmjQOaNYYWRfKymA`

## テンプレート派生時の更新チェックリスト

1. `.agents/rules/00_project.md`: Repository / Docs Worker / CI Preview Base URL / Figma URL / `fileKey`
2. `README.md`: リポジトリ名・説明・Figma URL
3. `docs/package.json`: `name`
4. `docs/cloudflare.config.ts`: `worker.name`
5. `docs/src/lib/shared.ts`: `appName`・`gitConfig`
6. `.github/workflows/preview.yml` / `.github/workflows/deploy-docs.yml`: `nlkomaru/secret-manager@v2` の `project`
7. `.github/release-drafter.yml`: `name-template`
8. `app/`: 実プロジェクトに差し替え、`check.yml` / `preview.yml` / `Taskfile.yml` のビルド・テストコマンドを更新

## バージョン管理・品質基準

- ブランチは最新の `main` から作成し、PR の base は `main` にする。
- コミットメッセージと PR タイトルは英語・gitmoji 先頭（例: `✨ Add preview gallery`）。
- コミット、PR、Issue、コード、ドキュメントに AI エージェントの署名（`Co-Authored-By` 等）を記載しない。
- 秘密情報や認証情報をコミットしない。
- 必須 CI チェックと PR `preview` が通るまでマージせず、ブランチ保護をバイパスしない。
