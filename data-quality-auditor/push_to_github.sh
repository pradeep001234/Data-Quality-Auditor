#!/usr/bin/env bash
# Run this from inside the data-quality-auditor folder.
# 1. Create an EMPTY repo on GitHub first (no README/license/gitignore), named e.g. data-quality-auditor
# 2. Replace YOUR_GITHUB_URL below with that repo's URL (SSH or HTTPS)
set -e
YOUR_GITHUB_URL="git@github.com:<your-username>/data-quality-auditor.git"

git init
git add .
git commit -m "Initial commit: data quality auditor CLI"
git branch -M main
git remote add origin "$YOUR_GITHUB_URL"
git push -u origin main
