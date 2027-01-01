# app

`ci.nikomaru.dev/<repo>/<short_sha>/` 向けのプレビュー成果物パイプラインを検証するための、軽量・決定論的な幾何学パターン生成デモです。`uv` で依存関係を管理しています。

## 生成されるファイル

- `spirograph_lattice.png` (1200×900 RGB): `#fafbfc` / `#eaedf0` の座標グリッド上に描いた多調スピログラフと `#dc2626` の軌道アクセント
- `phyllotaxis_constellation.png` (1200×900 RGB): `#141924` のカード上に配置した黄金角（137.507764°）フィロタキシス螺旋とフィボナッチ強調ノード
- `index.html`: 両画像とメタデータ（解像度・SHA・直リンク）を表示するライトテーマ専用のプレビューギャラリー

## 実行方法

依存関係の同期とプレビュー生成:

```bash
uv run --project app --frozen python app/generate_patterns.py --out-dir preview-artifacts --sha local
```

主なオプション:

- `--out-dir`: 出力ディレクトリ（既定: `preview-artifacts`）
- `--sha`: ヘッダー・バッジ・HTML に埋め込む短縮 SHA（既定: `local`）

## テスト

```bash
uv run --project app --frozen pytest app/test_generate_patterns.py
```

依存関係を更新した場合は `uv lock --project app` を実行し、`app/uv.lock` をコミットしてください。

## 実プロジェクトへの置き換え

このテンプレートの `app/` は任意の技術スタックへ置き換える前提です。

- **Web / フロントエンド**: `app/` を Vite / Next.js / TanStack Start などのアプリに置き換え、`.github/workflows/preview.yml` の `preview-app` ジョブをビルド・プレビュー生成コマンドへ変更します。
- **Tauri / Rust / Go**: `app/` にソースとビルド設定を配置し、`preview-app` でビルドまたはスクリーンショット / レポート出力を行います。
- **Unity**:
  - `app/` 配下に Unity プロジェクトを置く場合は、CI のビルド作業ディレクトリを `app/` に合わせます。
  - リポジトリ直下に Unity プロジェクトを置く必要がある場合は、`docs/` を `~docs/` のように Unity のインポート対象外ディレクトリへ退避させ、`app/` の代わりにルートから参照する構成へ切り替えてください。

置き換え時は `.github/workflows/preview.yml`、`Taskfile.yml`、`README.md`、`.agents/rules/00_project.md` のコマンドとパスも合わせて更新してください。
