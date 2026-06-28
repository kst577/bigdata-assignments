#!/usr/bin/env bash
#
# One-command setup + push for the Big Data assignments repo.
# Run this on YOUR Mac, inside the "bigdata-assignments" folder:
#
#     cd /path/to/bigdata-assignments
#     bash push_to_github.sh                 # uses repo name "bigdata-assignments"
#     bash push_to_github.sh my-repo-name    # or pass a custom name
#
# It commits the work authored as you (no AI attribution), creates a PUBLIC
# GitHub repo under your account, and pushes. If the GitHub CLI (gh) is not
# installed, it stops after the local commit and prints the exact remote
# commands to finish from github.com.

set -euo pipefail

REPO_NAME="${1:-bigdata-assignments}"
AUTHOR_NAME="Kollipara Sai Teja"

cd "$(cd "$(dirname "$0")" && pwd)"
echo "==> Repository folder: $(pwd)"
echo "==> Target repo name : $REPO_NAME"

# --- git identity -----------------------------------------------------------
# Force the commit author name to you. Reuse your existing git email if set;
# otherwise ask for the email tied to your GitHub account so the commit links
# to your profile (avatar + "authored by you").
EMAIL="$(git config --global user.email 2>/dev/null || true)"
if [ -z "$EMAIL" ]; then
  printf "Enter the email tied to your GitHub account: "
  read -r EMAIL
fi

# --- init + commit ----------------------------------------------------------
if [ ! -d .git ]; then
  git init -b main >/dev/null 2>&1 || { git init >/dev/null; git checkout -b main >/dev/null 2>&1 || true; }
fi
git config user.name  "$AUTHOR_NAME"
git config user.email "$EMAIL"

git add .
if git diff --cached --quiet; then
  echo "==> Nothing new to commit."
else
  git commit -m "Add Big Data assignments: 1 (SQLite) and 2 (BigQuery NCAA)"
  echo "==> Committed as: $AUTHOR_NAME <$EMAIL>"
fi

# --- create remote + push ---------------------------------------------------
if command -v gh >/dev/null 2>&1 && gh auth status >/dev/null 2>&1; then
  echo "==> Creating public repo and pushing via gh ..."
  gh repo create "$REPO_NAME" --public --source=. --remote=origin --push
  echo "==> Done. URL: $(gh repo view "$REPO_NAME" --json url -q .url 2>/dev/null || echo 'see github.com')"
else
  echo
  echo "gh CLI not found or not logged in. Finish in two steps:"
  echo "  1) Create an EMPTY public repo named '$REPO_NAME' at: https://github.com/new"
  echo "     (do NOT add a README/.gitignore there)"
  echo "  2) Back here, run (replace <your-username>):"
  echo "       git remote add origin https://github.com/<your-username>/$REPO_NAME.git"
  echo "       git push -u origin main"
fi
