#!/usr/bin/env bash
set -euo pipefail
export GIT_TERMINAL_PROMPT=0
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
git init -q "$root"
cd "$root"
source=https://github.com/AndrewLamSingapore/AndrewLamSingapore.git
fetch_main() {
  timeout 45s git -c credential.helper= fetch --quiet --no-tags "$1" refs/heads/main
}
fetch_main "$source"
canonical=$(git rev-parse FETCH_HEAD)
failed=0
for host in gitee.com atomgit.com; do
  if ! fetch_main "https://$host/AndrewLamSingapore/AndrewLamSingapore.git"; then
    echo "$host unavailable"; failed=1; continue
  fi
  mirror=$(git rev-parse FETCH_HEAD)
  if ! fetch_main "$source"; then
    echo "$host canonical recheck unavailable"; failed=1; continue
  fi
  current=$(git rev-parse FETCH_HEAD)
  if [[ "$current" != "$canonical" ]]; then
    echo "Canonical advanced during observation: $canonical -> $current"
    canonical=$current
  fi
  if [[ "$mirror" == "$canonical" ]]; then
    echo "$host exact parity $mirror"
  elif git merge-base --is-ancestor "$mirror" "$canonical"; then
    echo "$host stale: $(git rev-list --count "$mirror..$canonical") commits; expected $canonical observed $mirror"
    failed=1
  elif git merge-base --is-ancestor "$canonical" "$mirror"; then
    echo "$host ahead of canonical snapshot; recheck required"
    failed=1
  else
    echo "$host divergent or unrelated history; expected $canonical observed $mirror"
    failed=1
  fi
done
exit "$failed"
