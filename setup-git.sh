#!/bin/bash
# Run this once, from inside the pulsefi-ai folder, before Step 1 of EASY_DEPLOY.md.
# It does all the local git typing for you — you only need to create the
# empty GitHub repo yourself (a website can't be automated from a script).
set -e

if [ -d ".git" ]; then
  echo "This folder is already a git repo — skipping 'git init'."
else
  git init
  echo "✓ git initialized"
fi

git add .
git commit -m "Initial commit — PulseFi AI" || echo "(nothing new to commit)"
echo "✓ files committed"

echo ""
echo "Next: create an empty repo at https://github.com/new (no README, no .gitignore, no license — you already have those)."
echo "Then come back and run these two lines, replacing YOUR-USERNAME:"
echo ""
echo "  git remote add origin https://github.com/YOUR-USERNAME/pulsefi-ai.git"
echo "  git branch -M main"
echo "  git push -u origin main"
