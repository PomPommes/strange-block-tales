#!/bin/sh
# run/save.sh "message": commit story/history.json and run/state.json and push them to main.
set -u
cd "$(dirname "$0")/.." || exit 1
die() { echo "save: FAILED: $1" >&2; exit 1; }
[ $# -eq 1 ] && [ -n "$1" ] || die 'usage: run/save.sh "message"'
[ "$(git symbolic-ref --short HEAD)" = main ] || die "not on branch main"
files="story/history.json run/state.json"

# shellcheck disable=SC2086
if ! git diff --quiet HEAD -- $files; then
  git -c user.name=Claude -c user.email=noreply@anthropic.com commit -q -m "$1" -- $files || die "commit"
fi

for try in 1 2 3 4; do
  if git fetch -q origin main; then
    # never push anything but the two records
    other=$(git log --format= --name-only origin/main..HEAD | grep -vxE 'story/history.json|run/state.json|' || true)
    [ -z "$other" ] || die "local main has other unpushed commits: $other"
    if ! git -c user.name=Claude -c user.email=noreply@anthropic.com rebase -q --autostash origin/main; then
      git rebase --abort
      die "conflict with origin/main: another run changed the records"
    fi
    git push -q origin HEAD:refs/heads/main && { echo "save: pushed"; exit 0; }
  fi
  echo "save: attempt $try failed, retrying" >&2
  sleep $((try * 5))
done
die "could not push to main"
