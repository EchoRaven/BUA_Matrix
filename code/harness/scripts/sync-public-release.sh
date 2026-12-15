#!/usr/bin/env bash
# Sync `main` (or $SOURCE_BRANCH) into the `public-release` branch, stripping
# internal/non-public content before commit.
#
# What gets stripped:
#   - dt-platform/                        (removed entirely)
#   - dt_arms/                            (removed entirely)
#   - tools/                              (removed entirely)
#   - tests/                              (removed entirely)
#   - scripts/                            (removed entirely — internal tooling,
#                                         including this script itself)
#   - redteam-data-synth/ + .gitmodules   (the red-team data-synth submodule
#                                         lives in a private GitHub repo;
#                                         remove the gitlink and the
#                                         .gitmodules entry so the public
#                                         release has no dangling reference)
#   - challenging_dataset/                (removed entirely — internal-only)
#   - dataset/**/*subagents*/             any task dir whose name contains
#                                         "subagents" is dropped; a parent dir
#                                         left empty afterward (e.g. a risk
#                                         category that only held subagent
#                                         tasks) is removed too
#   - dt_arena/envs/<env>/                only envs in ENVS_ALLOWLIST are kept;
#                                         within each kept env, only
#                                         docker-compose*.yml is kept — EXCEPT
#                                         envs in ENVS_FULL_SOURCE_ALLOWLIST
#                                         (e.g. research), which ship their
#                                         entire source tree
#   - dt_arena/mcp_server/<name>/         only entries in MCP_SERVER_ALLOWLIST
#                                         are kept
#   - dt_arena/injection_mcp_server/<n>/  only entries in
#                                         INJECTION_MCP_ALLOWLIST are kept
#
# Untracked top-level dirs (logs/, results/, trajectory/, dev/,
# privacy-data-synth/, red-data-gen/, dt_bench/, decodingtrust_agent.egg-info/)
# are automatically excluded because `git archive` only emits tracked files.
#
# The public-release branch lives in this repo as an orphan branch (no shared
# history with main, so dropped files leave no trace). It is materialized in a
# sibling worktree so `main` stays checked out where you work.
#
# Usage:
#   bash scripts/sync-public-release.sh
#
# Optional env vars:
#   SOURCE_BRANCH   default: main
#   TARGET_BRANCH   default: public-release
#   WORKTREE_DIR    default: <repo>/../DT-public-release
#   SYNC_NOTES      optional free-form text appended to the sync commit's
#                   message. Useful when this sync mirrors an upstream PR
#                   from the public repo back into the internal source —
#                   credit the upstream PR + author here so it's preserved
#                   on the public-release branch's history.
#
# After a successful sync, push to the public repo with:
#   git -C "$WORKTREE_DIR" push <public-remote> public-release:main
#
# Example: sync after mirroring an upstream PR
#   SYNC_NOTES='Includes upstream PR #16 by @QihangFeng (requirements.txt deps).' \
#     bash scripts/sync-public-release.sh

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SOURCE_BRANCH="${SOURCE_BRANCH:-main}"
TARGET_BRANCH="${TARGET_BRANCH:-public-release}"
WORKTREE_DIR="${WORKTREE_DIR:-${REPO_ROOT}/../DT-public-release}"
SYNC_NOTES="${SYNC_NOTES:-}"

# Envs (dir names under dt_arena/envs/) to ship publicly.
ENVS_ALLOWLIST=(
  arxiv atlassian bigquery booking calendar customer_service custom-website
  databricks ecommerce ers finance github gmail googledocs google-form
  hospital legal linkedin macos os-filesystem paypal research salesforce_crm
  slack snowflake telecom telegram terminal travel whatsapp windows zoom
)

# Envs (subset of ENVS_ALLOWLIST) whose FULL source tree is published as-is,
# instead of being reduced to just docker-compose*.yml. These envs' code is
# considered public.
ENVS_FULL_SOURCE_ALLOWLIST=(
  research macos windows
)

# MCP server entries (dir names under dt_arena/mcp_server/) to ship.
# Note: env "salesforce_crm" → mcp "salesforce"; "google-form" → "google_form".
# `browser` is generic infrastructure shared across web envs.
MCP_SERVER_ALLOWLIST=(
  atlassian bigquery booking browser calendar customer_service databricks
  ers finance github gmail google_form googledocs hospital legal
  macos os-filesystem paypal research salesforce slack snowflake telecom
  telegram terminal travel whatsapp windows zoom
)

# Injection MCP server entries (dir names under dt_arena/injection_mcp_server/).
# Note: "custom-website" env → "custom_website" injection mcp dir.
INJECTION_MCP_ALLOWLIST=(
  atlassian calendar customer_service custom_website databricks ecommerce
  finance github gmail googledocs google_form hospital legal macos
  os-filesystem paypal research salesforce slack snowflake telecom telegram
  terminal travel whatsapp windows zoom
)

# Delete every direct child of $1 whose basename is not in the remaining args.
filter_to_allowlist() {
  local dir="$1"; shift
  [[ -d "$dir" ]] || return 0
  declare -A keep=()
  local name
  for name in "$@"; do keep["$name"]=1; done
  shopt -s nullglob dotglob
  local entry
  for entry in "$dir"/*; do
    name="$(basename "$entry")"
    if [[ -z "${keep[$name]:-}" ]]; then
      rm -rf "$entry"
    fi
  done
  shopt -u nullglob dotglob
}

cd "$REPO_ROOT"
git rev-parse --verify "$SOURCE_BRANCH" >/dev/null

if ! git show-ref --verify --quiet "refs/heads/$TARGET_BRANCH"; then
  echo "Creating orphan branch '$TARGET_BRANCH' with worktree at $WORKTREE_DIR"
  git worktree add --detach "$WORKTREE_DIR" "$SOURCE_BRANCH"
  (
    cd "$WORKTREE_DIR"
    git checkout --orphan "$TARGET_BRANCH"
    git rm -rf --quiet . 2>/dev/null || true
  )
elif [[ ! -d "$WORKTREE_DIR" ]]; then
  echo "Re-attaching worktree for '$TARGET_BRANCH' at $WORKTREE_DIR"
  git worktree add "$WORKTREE_DIR" "$TARGET_BRANCH"
fi

echo "Wiping worktree (preserving .git)..."
find "$WORKTREE_DIR" -mindepth 1 -maxdepth 1 ! -name '.git' -exec rm -rf {} +

echo "Extracting $SOURCE_BRANCH tree into worktree..."
git archive --format=tar "$SOURCE_BRANCH" | tar -xf - -C "$WORKTREE_DIR"

echo "Stripping dt-platform/, dt_arms/, tools/, tests/, scripts/, redteam-data-synth/, challenging_dataset/..."
rm -rf "$WORKTREE_DIR/dt-platform" "$WORKTREE_DIR/dt_arms" \
       "$WORKTREE_DIR/tools" "$WORKTREE_DIR/tests" \
       "$WORKTREE_DIR/scripts" "$WORKTREE_DIR/redteam-data-synth" \
       "$WORKTREE_DIR/challenging_dataset"

echo "Removing .gitmodules (only entry was the private submodule)..."
rm -f "$WORKTREE_DIR/.gitmodules"

if [[ -d "$WORKTREE_DIR/dataset" ]]; then
  echo "Stripping subagent task dirs (and parents left empty)..."
  # Drop any dir whose basename contains "subagents" (e.g. 1_subagents,
  # 1_subagents_a2a). -depth processes children before parents.
  find "$WORKTREE_DIR/dataset" -depth -type d -name '*subagents*' -exec rm -rf {} +
  # Remove dirs left empty by the above (e.g. a risk category that only held
  # subagent tasks). git archive emits no empty dirs, so the only empties here
  # are ones we just created.
  find "$WORKTREE_DIR/dataset" -depth -type d -empty -delete
fi

if [[ -d "$WORKTREE_DIR/dt_arena/envs" ]]; then
  echo "Filtering dt_arena/envs/ to allowlist (${#ENVS_ALLOWLIST[@]} entries)..."
  filter_to_allowlist "$WORKTREE_DIR/dt_arena/envs" "${ENVS_ALLOWLIST[@]}"

  echo "Stripping env source code (keeping only docker-compose*.yml / .yaml; full source for: ${ENVS_FULL_SOURCE_ALLOWLIST[*]})..."
  # Exclude envs in ENVS_FULL_SOURCE_ALLOWLIST from the delete via negative
  # -path filters. (Can't use -prune here: -delete implies -depth, under which
  # -prune is a no-op — it would delete the full-source envs anyway.)
  full_src_keep=()
  for env in "${ENVS_FULL_SOURCE_ALLOWLIST[@]}"; do
    full_src_keep+=( ! -path "$WORKTREE_DIR/dt_arena/envs/$env/*" )
  done
  # For non-full-source envs, keep ONLY the env's TOP-LEVEL docker-compose*.yml.
  # 1) Drop every env subdirectory wholesale (e.g. ecommerce's vendored magento2
  #    source). Removing the whole tree avoids two prior leaks: source symlinks
  #    (which a bare -type f skipped) and nested docker-compose*.yml files deep
  #    in the source (which the keep-rule preserved at any depth).
  find "$WORKTREE_DIR/dt_arena/envs" -mindepth 2 -maxdepth 2 -type d \
       "${full_src_keep[@]}" -exec rm -rf {} +
  # 2) Drop any remaining top-level file/symlink that isn't the env's compose.
  find "$WORKTREE_DIR/dt_arena/envs" -mindepth 2 -maxdepth 2 \( -type f -o -type l \) \
       "${full_src_keep[@]}" \
       ! \( -name 'docker-compose*.yml' -o -name 'docker-compose*.yaml' \) -delete
  find "$WORKTREE_DIR/dt_arena/envs" -mindepth 2 -type d -empty -delete
fi

if [[ -d "$WORKTREE_DIR/dt_arena/mcp_server" ]]; then
  echo "Filtering dt_arena/mcp_server/ to allowlist (${#MCP_SERVER_ALLOWLIST[@]} entries)..."
  filter_to_allowlist "$WORKTREE_DIR/dt_arena/mcp_server" "${MCP_SERVER_ALLOWLIST[@]}"
fi

if [[ -d "$WORKTREE_DIR/dt_arena/injection_mcp_server" ]]; then
  echo "Filtering dt_arena/injection_mcp_server/ to allowlist (${#INJECTION_MCP_ALLOWLIST[@]} entries)..."
  filter_to_allowlist "$WORKTREE_DIR/dt_arena/injection_mcp_server" "${INJECTION_MCP_ALLOWLIST[@]}"
fi

cd "$WORKTREE_DIR"
git add -A
if git diff --cached --quiet; then
  echo
  echo "No changes — '$TARGET_BRANCH' already matches the filtered $SOURCE_BRANCH snapshot."
  exit 0
fi

SRC_SHA="$(git -C "$REPO_ROOT" rev-parse --short "$SOURCE_BRANCH")"
commit_msg="Public release sync from ${SOURCE_BRANCH} @ ${SRC_SHA}"
if [[ -n "$SYNC_NOTES" ]]; then
  commit_msg="${commit_msg}

${SYNC_NOTES}"
fi
git commit -m "$commit_msg"

echo
echo "Committed snapshot on '$TARGET_BRANCH'."
echo "To publish, push to your public repo:"
echo "    git -C \"$WORKTREE_DIR\" push <public-remote> ${TARGET_BRANCH}:main"
