#!/usr/bin/env bash
set -euo pipefail
# Зеркалирование main в оба remote.
for remote in origin gitlab; do
  if ! git remote get-url "$remote" >/dev/null 2>&1; then
    echo "remote '$remote' не настроен" >&2
    exit 1
  fi
  git push "$remote" main
done
