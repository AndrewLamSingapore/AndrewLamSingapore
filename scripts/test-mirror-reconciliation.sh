#!/usr/bin/env bash
set -euo pipefail
script="$(cd "$(dirname "$0")" && pwd)/mirror-reconciliation.sh"
root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
git init -q -b main "$root/source"
git -C "$root/source" -c user.name=Fixture -c user.email=fixture@example.invalid commit -qm first --allow-empty
git clone -q "$root/source" "$root/stale"
git -C "$root/source" -c user.name=Fixture -c user.email=fixture@example.invalid commit -qm second --allow-empty
git clone -q "$root/source" "$root/equal"
git clone -q "$root/source" "$root/ahead"
git -C "$root/ahead" -c user.name=Fixture -c user.email=fixture@example.invalid commit -qm ahead --allow-empty
git clone -q "$root/stale" "$root/divergent"
git -C "$root/divergent" -c user.name=Fixture -c user.email=fixture@example.invalid commit -qm divergent --allow-empty
git init -q -b main "$root/unrelated"
git -C "$root/unrelated" -c user.name=Fixture -c user.email=fixture@example.invalid commit -qm unrelated --allow-empty
git init -q -b other "$root/missing"
git -C "$root/missing" -c user.name=Fixture -c user.email=fixture@example.invalid commit -qm missing --allow-empty
check() {
  local target=$1 expected=$2 status=$3 output actual=0
  output=$(bash "$script" "$root/source" "$root/equal" "$root/$target" 2>&1) || actual=$?
  [[ "$actual" == "$status" ]] && grep -Fq "$expected" <<<"$output" || { echo "$output"; exit 1; }
  echo "PASS $target"
}
check equal 'atomgit exact parity' 0
check stale 'atomgit stale: 1 commits' 1
check ahead 'atomgit ahead' 1
check divergent 'atomgit divergent' 1
check unrelated 'atomgit divergent' 1
check absent 'atomgit unavailable' 1
check missing 'atomgit unavailable' 1

# Intercept only the final canonical fetch, using disposable local repositories.
mkdir "$root/bin"
real_git=$(command -v git)
export FIXTURE_REAL_GIT="$real_git" FIXTURE_SOURCE="$root/source" FIXTURE_COUNT="$root/count"
cat > "$root/bin/git" <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
if [[ " $* " == *" fetch "* && " $* " == *" $FIXTURE_SOURCE "* ]]; then
  n=0
  if [[ -f "$FIXTURE_COUNT" ]]; then read -r n < "$FIXTURE_COUNT"; fi
  n=$((n+1))
  echo "$n" > "$FIXTURE_COUNT"
  if [[ "$n" == 2 ]]; then
    "$FIXTURE_REAL_GIT" -C "$FIXTURE_SOURCE" -c user.name=Fixture -c user.email=fixture@example.invalid commit -qm concurrent --allow-empty
  fi
fi
exec "$FIXTURE_REAL_GIT" "$@"
EOF
chmod +x "$root/bin/git"
actual=0
output=$(PATH="$root/bin:$PATH" bash "$script" "$root/source" "$root/equal" "$root/equal" 2>&1) || actual=$?
[[ "$actual" == 1 ]] && grep -Fq 'Canonical changed during observation' <<<"$output" || { echo "$output"; exit 1; }
echo 'PASS concurrent canonical advance'
