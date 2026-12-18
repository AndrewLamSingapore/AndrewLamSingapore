#!/usr/bin/env bash
set -euo pipefail
export GIT_TERMINAL_PROMPT=0
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
git init -q "$root"
cd "$root"
source=${1:-https://github.com/AndrewLamSingapore/AndrewLamSingapore.git}
gitee=${2:-https://gitee.com/AndrewLamSingapore/AndrewLamSingapore.git}
atomgit=${3:-https://atomgit.com/AndrewLamSingapore/AndrewLamSingapore.git}
fetch_main() {
  timeout 45s git -c credential.helper= fetch --quiet --no-tags --filter=blob:none "$1" refs/heads/main
}
fetch_main "$source"
canonical=$(git rev-parse FETCH_HEAD)
failed=0
for host in gitee atomgit; do
  if ! fetch_main "${!host}"; then
    echo "$host unavailable"; failed=1; continue
  fi
  mirror=$(git rev-parse FETCH_HEAD)
  if [[ "$mirror" == "$canonical" ]]; then
    echo "$host exact parity $mirror"
  elif git merge-base --is-ancestor "$mirror" "$canonical"; then
    echo "$host stale: $(git rev-list --count "$mirror..$canonical") commits"
    failed=1
  elif git merge-base --is-ancestor "$canonical" "$mirror"; then
    echo "$host ahead of canonical snapshot"; failed=1
  else
    echo "$host divergent or unrelated history"; failed=1
  fi
done
fetch_main "$source"
if [[ "$(git rev-parse FETCH_HEAD)" != "$canonical" ]]; then
  echo "Canonical changed during observation; retry required"
  failed=1
fi
exit "$failed"
