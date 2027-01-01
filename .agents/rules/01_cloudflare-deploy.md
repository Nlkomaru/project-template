# Cloudflare Deploy Rules

Cloudflare Workers / Pages の開発・ビルド・デプロイには `wrangler` ではなく **`cf` CLI**（`cf` パッケージ）を使用する。

## 基本方針

- ローカルで単発実行する場合は `pnpx cf`（`pnpm dlx cf`）または `pnpm exec cf` を使用する。`wrangler` は使用しない。
- `package.json` の scripts では `cf dev` / `cf build` / `cf deploy` / `cf workers types` を使用する。
- 依存パッケージ（`cf`, `varlock`, `vite-plus`）および GitHub Actions の action はバージョンまたはコミット SHA を固定する。
- CI では以下の環境変数を必ず設定する。
  - `CF_SEND_TELEMETRY: "false"`
  - `VARLOCK_TELEMETRY_DISABLED: "1"`
- `docs/cloudflare.config.ts` では最初から以下を有効にする。
  - `workersDev: true`
  - `previewUrls: true`

## 初回デプロイ（Bootstrap）

PR プレビューで実行する `cf workers versions create` は、対象 Worker が Cloudflare 上に未作成だと失敗する。

新規リポジトリや Worker 名変更後は、PR プレビューを通す前にローカル CLI から初回デプロイを実行して Worker を作成する。

```bash
pnpm --dir docs run build
pnpm --dir docs run deploy
```

またはビルド済み成果物に対して直接実行する。

```bash
pnpx cf deploy out --mode production
```

## 禁止事項（Hard Constraints）

- PR `preview` が「Worker がまだ存在しない」エラーで失敗した場合、**初回デプロイ目的で PR をマージしてはいけない**。先にローカルまたは明示的な `cf deploy` / `pnpm --dir docs run deploy` で Worker を作成し、`preview` を再実行して成功とプレビュー URL を確認してからマージする。
- 必須 CI チェックまたは PR `preview` が失敗している状態でマージしない。
- `main` ブランチ保護や必須チェックをバイパス（`--admin` など）しない。
