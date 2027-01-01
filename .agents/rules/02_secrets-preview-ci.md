# Secrets & CI Preview Rules

## シークレット管理

- GitHub Actions でのシークレット取得には **`nlkomaru/secret-manager@v2`**（AWS SSM Parameter Store + GitHub Actions OIDC）を使用する。GitHub Secrets は使用しない。
- ワークフローに `permissions: id-token: write` を付与する。
- `shared-keys` を明示的に列挙し、不要なキーをジョブへ渡さない。
  - Cloudflare デプロイ / プレビュー用: `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN`
  - `ci.nikomaru.dev` R2 アップロード用: `NIKO_CI_AWS_ACCESS_KEY_ID`, `NIKO_CI_AWS_SECRET_ACCESS_KEY`, `NIKO_CI_AWS_REGION`, `NIKO_CI_BUCKET_NAME`, `NIKO_CI_S3_URL`
- 外部 fork や `dependabot[bot]` からの PR では OIDC シークレット取得とデプロイ・アップロードを実行しない（`github.actor != 'dependabot[bot]' && github.event.pull_request.head.repo.full_name == github.repository`）。

## varlock スキーマ運用

Cloudflare デプロイと R2 アップロードの両方で **`varlock`**（`.env.schema` + `varlock run`）を使用する。

- Cloudflare デプロイ用: `docs/deploy/.env.schema`
- `ci.nikomaru.dev` R2 アップロード用: `.github/env/ci-preview/.env.schema`
- すべての `.env.schema` は先頭ヘッダと変数定義の間に必ず `# ---` 区切り行を入れる。
- `.env.schema` は Git で追跡する（`.gitignore` の `!.env.schema` を維持）。実値を含む `.env` / `.env.local` はコミットしない。

```env
# @defaultSensitive=true @defaultRequired=true
# ---
EXAMPLE_SECRET=
```

## `ci.nikomaru.dev/<repo>/<short_sha>/` プレビューアップロード

- ワークフロー環境変数に `AWS_EC2_METADATA_DISABLED: "true"` を設定する。
- OIDC で取得した AWS 認証情報から R2 の静的アクセスキーへ切り替える際、`.github/scripts/upload-ci-preview.sh` 内で必ず **`AWS_SESSION_TOKEN=""`** を明示的に空文字で上書きする。
- `aws s3 cp` で成果物ディレクトリを再帰アップロードしたうえで、`<artifacts_dir>/index.html` が存在する場合は末尾スラッシュ付きのキー（`<repo>/<short_sha>/`）にも `content-type: text/html` で `aws s3api put-object` し、ディレクトリ URL が正しく HTML を返すようにする。
- PR へのプレビューコメントは単一コメントを維持し、`gh pr comment "$PR_NUMBER" --body-file ... --edit-last --create-if-none` で更新する。
