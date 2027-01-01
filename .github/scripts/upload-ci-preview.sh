#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 3 ]; then
  echo "Usage: $0 <artifacts_dir> <project_slug> <short_sha>" >&2
  exit 1
fi

artifacts_dir="$1"
project_slug="$2"
short_sha="$3"

if [ ! -d "$artifacts_dir" ]; then
  echo "Error: artifacts directory not found: $artifacts_dir" >&2
  exit 1
fi

# Switch from GitHub Actions OIDC session credentials to R2 static keys.
export AWS_ACCESS_KEY_ID="$NIKO_CI_AWS_ACCESS_KEY_ID"
export AWS_SECRET_ACCESS_KEY="$NIKO_CI_AWS_SECRET_ACCESS_KEY"
export AWS_SESSION_TOKEN=""
export AWS_REGION="$NIKO_CI_AWS_REGION"
export AWS_EC2_METADATA_DISABLED="true"

aws s3 cp "$artifacts_dir" \
  "s3://${NIKO_CI_BUCKET_NAME}/${project_slug}/${short_sha}" \
  --recursive \
  --endpoint-url "$NIKO_CI_S3_URL" \
  --only-show-errors

if [ -f "$artifacts_dir/index.html" ]; then
  aws s3api put-object \
    --bucket "$NIKO_CI_BUCKET_NAME" \
    --key "${project_slug}/${short_sha}/" \
    --body "$artifacts_dir/index.html" \
    --content-type "text/html" \
    --endpoint-url "$NIKO_CI_S3_URL" \
    > /dev/null
fi
