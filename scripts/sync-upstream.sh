#!/usr/bin/env bash
# 把 MOVO 上游开源版本的更新合并进本地二开分支。
#
#   main : 上游纯净镜像，只允许快进，永不提交
#   dev  : 二开集成分支，所有定制提交都在这里
#
# 用法： ./scripts/sync-upstream.sh
# 可覆盖： UPSTREAM_REMOTE=upstream BASE_BRANCH=main DEV_BRANCH=dev
set -euo pipefail

UPSTREAM_REMOTE="${UPSTREAM_REMOTE:-upstream}"
UPSTREAM_BRANCH="${UPSTREAM_BRANCH:-main}"
BASE_BRANCH="${BASE_BRANCH:-main}"   # 上游镜像分支（只快进）
DEV_BRANCH="${DEV_BRANCH:-dev}"      # 二开集成分支

cd "$(git rev-parse --show-toplevel)"

die()  { printf '\033[31m✗ %s\033[0m\n' "$*" >&2; exit 1; }
info() { printf '\033[36m▶ %s\033[0m\n' "$*"; }
ok()   { printf '\033[32m✓ %s\033[0m\n' "$*"; }

# 只检查已跟踪文件的改动；未跟踪文件不影响合并
[[ -z "$(git status --porcelain --untracked-files=no)" ]] || die "工作区不干净，请先 commit 或 stash"

info "拉取 $UPSTREAM_REMOTE ..."
git fetch --prune "$UPSTREAM_REMOTE" --tags

OLD_BASE="$(git rev-parse --short "$BASE_BRANCH")"
info "$BASE_BRANCH 快进到 $UPSTREAM_REMOTE/$UPSTREAM_BRANCH"
git checkout --quiet "$BASE_BRANCH"
git merge --ff-only "$UPSTREAM_REMOTE/$UPSTREAM_BRANCH" \
  || die "$BASE_BRANCH 上出现了本地提交（不应发生），请先处理"
NEW_BASE="$(git rev-parse --short "$BASE_BRANCH")"

if [[ "$OLD_BASE" == "$NEW_BASE" ]]; then
  ok "上游无更新，仍停在 ${NEW_BASE} ($(git describe --tags --abbrev=0 "$NEW_BASE" 2>/dev/null || echo '无 tag'))"
  git checkout --quiet "$DEV_BRANCH"
  exit 0
fi
ok "上游 ${OLD_BASE} -> ${NEW_BASE} （$(git describe --tags --abbrev=0 "$NEW_BASE" 2>/dev/null || echo '无 tag')）"

info "合并上游到 $DEV_BRANCH"
git checkout --quiet "$DEV_BRANCH"
if git merge --no-ff "$UPSTREAM_REMOTE/$UPSTREAM_BRANCH" \
     -m "chore(sync): merge upstream $NEW_BASE"; then
  ok "合并完成，无冲突"
else
  printf '\n'
  printf '\033[33m有冲突，需手工解决：\033[0m\n'
  git diff --name-only --diff-filter=U | sed 's/^/   - /'
  printf '\n解决后： git add -A && git commit\n'
  printf '放弃：   git merge --abort\n'
  exit 1
fi

printf '\n'
info "二开提交数：$(git rev-list --count "$BASE_BRANCH..$DEV_BRANCH")"
git log --oneline "$BASE_BRANCH..$DEV_BRANCH" | head -20
